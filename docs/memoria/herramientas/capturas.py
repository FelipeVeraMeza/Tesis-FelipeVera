"""
Capturas del sistema para la memoria.

Uso:  python capturas.py <ruta_proyecto> <carpeta_salida> [url_base]
"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

PROYECTO = Path(sys.argv[1])
SALIDA = Path(sys.argv[2])
BASE = sys.argv[3] if len(sys.argv) > 3 else "http://127.0.0.1:5000"
SALIDA.mkdir(parents=True, exist_ok=True)
ESCALA = 1.5


def pausa(pagina, ms=1400):
    pagina.wait_for_load_state("networkidle")
    pagina.wait_for_timeout(ms)


def ingresar(navegador, correo, ancho=1440, alto=900):
    ctx = navegador.new_context(viewport={"width": ancho, "height": alto}, device_scale_factor=ESCALA,
                                locale="es-CL")
    pagina = ctx.new_page()
    pagina.goto(f"{BASE}/login.html")
    pagina.fill("#correo", correo)
    pagina.fill("#contrasena", "1234")
    pagina.click("#btnIngresar")
    pagina.wait_for_url("**/dashboard.html")
    pausa(pagina, 2000)
    return ctx, pagina


def vista(pagina, nombre):
    pagina.click(f'.pestana[data-vista="{nombre}"]')
    pausa(pagina)


def foto(pagina, nombre, completa=False, elemento=None):
    ruta = SALIDA / f"{nombre}.png"
    if elemento:
        pagina.locator(elemento).first.screenshot(path=str(ruta))
    elif completa:
        # Se agranda la ventana en lugar de usar full_page, para que los
        # encabezados fijos de las tablas no queden superpuestos al contenido
        tamano = pagina.viewport_size
        alto = pagina.evaluate("document.documentElement.scrollHeight")
        pagina.set_viewport_size({"width": tamano["width"], "height": max(alto, tamano["height"])})
        pagina.wait_for_timeout(700)
        pagina.screenshot(path=str(ruta))
        pagina.set_viewport_size(tamano)
    else:
        pagina.screenshot(path=str(ruta))
    print("  ", ruta.name)


with sync_playwright() as p:
    nav = p.chromium.launch(channel="msedge")

    # --- Inicio de sesión ---
    ctx = nav.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=ESCALA)
    pag = ctx.new_page()
    pag.goto(f"{BASE}/login.html")
    pausa(pag)
    foto(pag, "01_inicio_sesion")
    ctx.close()

    # --- Perfil Gerente ---
    ctx, pag = ingresar(nav, "gerente@horizonte.cl")
    foto(pag, "02_resumen_gerente", completa=True)

    vista(pag, "procesos")
    foto(pag, "03_procesos", completa=True)
    pag.locator("#tarjetasProcesos [data-proceso]").first.click()
    pausa(pag)
    foto(pag, "04_detalle_proceso", completa=True)

    vista(pag, "indicadores")
    foto(pag, "05_indicadores", completa=True)
    if pag.locator("#vista-indicadores [data-detalle]").count():
        pag.locator("#vista-indicadores [data-detalle]").first.click()
        pausa(pag, 900)
        foto(pag, "06_ficha_indicador")
        pag.keyboard.press("Escape")
        if pag.locator("#indicadorCerrar").is_visible():
            pag.click("#indicadorCerrar")

    vista(pag, "tendencias")
    valor = pag.evaluate("""() => [...document.querySelectorAll('#selectorIndicador option')]
                              .find(o => o.textContent.includes('aceptación'))?.value""")
    if valor:
        pag.select_option("#selectorIndicador", valor)
        pausa(pag, 1500)
    foto(pag, "07_tendencias", elemento="#vista-tendencias .panel:has(#graficoTendencia)")

    vista(pag, "alertas")
    foto(pag, "08_alertas", completa=True)
    if pag.locator("#vista-alertas [data-alerta]").count():
        pag.locator("#vista-alertas [data-alerta]").first.click()
        pausa(pag, 800)
        foto(pag, "09_modal_alerta", elemento="#modalAlerta .modal-caja")
        pag.click("#modalConfirmar")
        pag.wait_for_selector("#modalResultado:not(.oculto)", timeout=60000)
        pausa(pag, 600)
        foto(pag, "10_notificacion_registrada", elemento="#modalAlerta .modal-caja")
        pag.click("#modalCerrar")

    vista(pag, "reportes")
    foto(pag, "11_reportes_gerente", completa=True)

    pag.click("#btnUsuario")
    pag.click("#btnIncidencia")
    pausa(pag, 800)
    foto(pag, "12_modal_incidencia", elemento="#modalIncidencia .modal-caja")
    ctx.close()

    # --- Reporte consolidado (PDF imprimible) ---
    ctx, pag = ingresar(nav, "gerente@horizonte.cl")
    vista(pag, "reportes")
    # Mismo pedido que hace el botón «Ver en pantalla», renderizado en la pestaña
    html = pag.evaluate(
        """async () => (await fetch('/api/reporte?proceso=criticos',
             {headers: {Authorization: 'Bearer ' + API.obtenerToken()}})).text()"""
    )
    rep = ctx.new_page()
    rep.set_viewport_size({"width": 1000, "height": 1300})
    rep.set_content(html, wait_until="networkidle")
    pausa(rep, 1200)
    rep.screenshot(path=str(SALIDA / "13_reporte_consolidado.png"), full_page=True)
    print("   13_reporte_consolidado.png")
    ctx.close()

    # --- Perfil Analista: carga de datos ---
    ctx, pag = ingresar(nav, "analista@horizonte.cl")
    foto(pag, "14_resumen_analista", completa=True)
    vista(pag, "reportes")
    pag.select_option("#procesoCarga", "cambios")
    pag.set_input_files("#archivoCarga", str(PROYECTO / "docs" / "plantillas" / "cambios.csv"))
    foto(pag, "15_carga_seleccion", elemento="#seccionCarga")
    pag.click('#formCarga button[type="submit"]')
    pausa(pag, 2500)
    foto(pag, "16_carga_resultado", elemento="#seccionCarga")
    foto(pag, "17_reportes_analista", completa=True)
    ctx.close()

    # --- Vista móvil ---
    ctx, pag = ingresar(nav, "gerente@horizonte.cl", ancho=390, alto=844)
    foto(pag, "18_movil_resumen")
    ctx.close()

    nav.close()
print("Listo:", SALIDA)
