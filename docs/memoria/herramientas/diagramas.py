"""
Diagramas de la memoria, generados como SVG y rasterizados con Playwright.

Uso:  python diagramas.py <carpeta_salida>
"""
import html
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

SALIDA = Path(sys.argv[1])
SALIDA.mkdir(parents=True, exist_ok=True)

TINTA = "#14213d"
SECUNDARIO = "#4a5568"
AZUL = "#1f4e79"
AZUL_SUAVE = "#e8f0f8"
BORDE = "#9fb3c8"
GRIS_SUAVE = "#f4f6f8"
FUENTE = "Arial, Helvetica, sans-serif"


def esc(t):
    return html.escape(str(t))


class Lienzo:
    def __init__(self, ancho, alto):
        self.ancho, self.alto, self.partes = ancho, alto, []

    def add(self, s):
        self.partes.append(s)

    def texto(self, x, y, t, tam=15, peso="normal", color=TINTA, ancla="middle", estilo="normal"):
        self.add(f'<text x="{x}" y="{y}" font-family="{FUENTE}" font-size="{tam}" font-weight="{peso}" '
                 f'font-style="{estilo}" fill="{color}" text-anchor="{ancla}">{esc(t)}</text>')

    def lineas(self, x, y, lineas, tam=14, color=SECUNDARIO, interlineado=1.35, ancla="middle", peso="normal"):
        for i, t in enumerate(lineas):
            self.texto(x, y + i * tam * interlineado, t, tam, peso, color, ancla)

    def caja(self, x, y, w, h, relleno="#ffffff", borde=AZUL, grosor=2, radio=10, discontinua=False):
        trazo = ' stroke-dasharray="7 5"' if discontinua else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radio}" fill="{relleno}" '
                 f'stroke="{borde}" stroke-width="{grosor}"{trazo}/>')

    def bloque(self, x, y, w, h, titulo, subtitulo=None, detalle=(), relleno="#ffffff", borde=AZUL,
               discontinua=False, tam_titulo=17):
        self.caja(x, y, w, h, relleno, borde, discontinua=discontinua)
        cy = y + 30
        self.texto(x + w / 2, cy, titulo, tam_titulo, "bold")
        if subtitulo:
            self.texto(x + w / 2, cy + 22, subtitulo, 13.5, "normal", AZUL)
            cy += 22
        self.lineas(x + w / 2, cy + 26, detalle, 13.5)

    def persona(self, cx, y, color=AZUL):
        self.add(f'<circle cx="{cx}" cy="{y + 14}" r="13" fill="{color}"/>')
        self.add(f'<path d="M {cx - 24} {y + 58} Q {cx - 24} {y + 30} {cx} {y + 30} Q {cx + 24} {y + 30} '
                 f'{cx + 24} {y + 58} Z" fill="{color}"/>')

    def cilindro(self, x, y, w, h, titulo, subtitulo, detalle=()):
        e = 16
        self.add(f'<path d="M {x} {y + e} L {x} {y + h - e} A {w / 2} {e} 0 0 0 {x + w} {y + h - e} '
                 f'L {x + w} {y + e}" fill="{AZUL_SUAVE}" stroke="{AZUL}" stroke-width="2"/>')
        self.add(f'<ellipse cx="{x + w / 2}" cy="{y + e}" rx="{w / 2}" ry="{e}" fill="#ffffff" stroke="{AZUL}" '
                 f'stroke-width="2"/>')
        self.texto(x + w / 2, y + e + 40, titulo, 17, "bold")
        self.texto(x + w / 2, y + e + 62, subtitulo, 13.5, "normal", AZUL)
        self.lineas(x + w / 2, y + e + 88, detalle, 13.5)

    def flecha(self, x1, y1, x2, y2, etiqueta=None, lado=0, discontinua=False, doble=False, ex=0, ey=0):
        trazo = ' stroke-dasharray="6 5"' if discontinua else ""
        inicio = ' marker-start="url(#punta-inicio)"' if doble else ""
        self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{SECUNDARIO}" stroke-width="1.8"'
                 f'{trazo} marker-end="url(#punta)"{inicio}/>')
        if etiqueta:
            mx, my = (x1 + x2) / 2 + ex, (y1 + y2) / 2 + ey
            lineas = etiqueta if isinstance(etiqueta, (list, tuple)) else [etiqueta]
            alto = 17 * len(lineas) + 6
            ancho = max(len(l) for l in lineas) * 6.9 + 16
            self.add(f'<rect x="{mx - ancho / 2}" y="{my - alto / 2}" width="{ancho}" height="{alto}" '
                     f'fill="#ffffff" opacity="0.95"/>')
            self.lineas(mx, my - alto / 2 + 15, lineas, 12.5, SECUNDARIO, 1.3)

    def ruta(self, puntos, etiqueta=None, discontinua=False, ex=0, ey=0):
        d = "M " + " L ".join(f"{x} {y}" for x, y in puntos)
        trazo = ' stroke-dasharray="6 5"' if discontinua else ""
        self.add(f'<path d="{d}" fill="none" stroke="{SECUNDARIO}" stroke-width="1.8"{trazo} '
                 f'marker-end="url(#punta)"/>')
        if etiqueta:
            (x1, y1), (x2, y2) = puntos[len(puntos) // 2 - 1], puntos[len(puntos) // 2]
            self.flecha(0, 0, 0, 0)  # no-op para mantener el orden de capas
            self.partes.pop()
            mx, my = (x1 + x2) / 2 + ex, (y1 + y2) / 2 + ey
            ancho = len(etiqueta) * 6.9 + 16
            self.add(f'<rect x="{mx - ancho / 2}" y="{my - 11}" width="{ancho}" height="22" fill="#ffffff"/>')
            self.texto(mx, my + 4, etiqueta, 12.5, color=SECUNDARIO)

    def svg(self):
        defs = (f'<defs><marker id="punta" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" '
                f'orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="{SECUNDARIO}"/></marker>'
                f'<marker id="punta-inicio" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" '
                f'orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="{SECUNDARIO}"/></marker></defs>')
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.ancho}" height="{self.alto}" '
                f'viewBox="0 0 {self.ancho} {self.alto}"><rect width="100%" height="100%" fill="#ffffff"/>'
                f'{defs}{"".join(self.partes)}</svg>')


# ------------------------------------------------------------------
# Figura 1 · Vista C1 · Contexto
# ------------------------------------------------------------------
def contexto():
    c = Lienzo(1400, 800)
    actores = [
        (190, "Gerente de TI", ["Consulta la vista ejecutiva", "y notifica desviaciones"]),
        (530, "Líder de proceso", ["Analiza cumplimiento", "y tendencias"]),
        (870, "Analista de proceso", ["Carga archivos", "y valida datos"]),
        (1210, "Administrador del sistema", ["Administra cargas, datos", "e incidencias"]),
    ]
    for x, nombre, accion in actores:
        c.persona(x, 20)
        c.texto(x, 104, nombre, 15.5, "bold")
        c.flecha(x, 116, x if abs(x - 700) < 1 else x + (700 - x) * 0.32, 300, accion, ey=-6)
    c.caja(310, 300, 780, 170, AZUL_SUAVE, AZUL, 2.5, 14)
    c.texto(700, 360, "Sistema de seguimiento y visualización de KPI", 23, "bold")
    c.texto(700, 392, "Gerencia de Tecnologías de la Información · AFP Horizonte", 15, color=AZUL)
    c.texto(700, 430, "Calcula, almacena y presenta los indicadores de los cuatro procesos críticos", 14, color=SECUNDARIO)
    externos = [
        (90, "Archivos CSV / Excel", ["Exportados por los responsables", "desde sus herramientas de gestión"]),
        (530, "Jira", ["Registros de cambios, incidentes", "y requerimientos (conector opcional)"]),
        (970, "Servidor de correo (SMTP)", ["Entrega de alertas a los", "responsables de proceso"]),
    ]
    for x, nombre, detalle in externos:
        c.bloque(x, 610, 340, 120, nombre, None, detalle, GRIS_SUAVE, BORDE, discontinua=True, tam_titulo=16)
    c.flecha(330, 610, 520, 472, "Carga de mediciones", ex=-40)
    c.flecha(700, 610, 700, 472, "Extracción mediante API", discontinua=True)
    c.flecha(880, 472, 1100, 610, "Notificaciones", ex=40)
    c.texto(700, 780, "Las líneas discontinuas representan sistemas externos al alcance del prototipo.", 13, color=SECUNDARIO, estilo="italic")
    return c


# ------------------------------------------------------------------
# Figura 2 · Vista C2 · Contenedores
# ------------------------------------------------------------------
def contenedores():
    c = Lienzo(1400, 860)
    c.persona(700, 16)
    c.texto(700, 102, "Usuarios de la Gerencia de TI", 15.5, "bold")
    c.texto(700, 122, "Gerente · Líder · Analista · Administrador", 13.5, color=SECUNDARIO)
    c.bloque(80, 200, 360, 170, "Aplicación web", "HTML · CSS · JavaScript · Chart.js",
             ["Se ejecuta en el navegador.", "Seis vistas de análisis según el perfil,", "carga de archivos y reportes."])
    c.flecha(660, 132, 330, 198, "Usa", ex=-10)
    c.caja(520, 170, 420, 520, "#fbfcfe", BORDE, 1.5, 14, discontinua=True)
    c.texto(730, 196, "Servidor de aplicación (Python)", 14, "bold", SECUNDARIO)
    c.bloque(560, 220, 340, 170, "API REST", "Python · Flask",
             ["Autenticación y control por perfil,", "endpoints en formato JSON,", "reportes y notificaciones."])
    c.bloque(560, 470, 340, 180, "Procesamiento", "pandas · NumPy",
             ["Validación de archivos (ETL),", "cálculo de los KPI, evaluación", "de estados y proyección lineal."])
    c.flecha(442, 290, 558, 290, ["HTTPS · JSON", "token firmado"], doble=True, ey=-30)
    c.flecha(730, 392, 730, 468, "Invoca", doble=True)
    c.cilindro(1020, 300, 300, 230, "Base de datos", "PostgreSQL · Supabase",
               ["9 tablas normalizadas (3FN)", "Row Level Security", "Acceso solo desde la API"])
    c.flecha(902, 330, 1018, 380, ["REST (PostgREST)", "clave de servicio"], doble=True, ex=-4, ey=-46)
    c.flecha(902, 560, 1018, 480, "Lee y registra", doble=True, ex=10, ey=34)
    c.bloque(80, 520, 360, 120, "Archivos CSV / Excel", None,
             ["Mediciones mensuales por proceso"], GRIS_SUAVE, BORDE, discontinua=True, tam_titulo=16)
    c.flecha(260, 518, 260, 372, "Se adjuntan en la carga")
    c.bloque(560, 730, 340, 100, "Jira (API)", None, ["Extracción opcional de registros"],
             GRIS_SUAVE, BORDE, discontinua=True, tam_titulo=16)
    c.flecha(730, 728, 730, 652, None, discontinua=True)
    c.bloque(1020, 640, 300, 110, "Servidor SMTP", None, ["Envío de alertas por correo"],
             GRIS_SUAVE, BORDE, discontinua=True, tam_titulo=16)
    c.ruta([(902, 240), (1370, 240), (1370, 695), (1322, 695)], discontinua=True)
    c.add('<rect x="1100" y="229" width="150" height="22" fill="#ffffff"/>')
    c.texto(1175, 245, "Alertas por correo", 12.5, color=SECUNDARIO)
    return c


# ------------------------------------------------------------------
# Figura 3 · Vista C3 · Componentes de la API
# ------------------------------------------------------------------
def componentes():
    c = Lienzo(1400, 760)
    c.bloque(30, 300, 200, 130, "Aplicación web", "api.js · dashboard.js", [], GRIS_SUAVE, BORDE, tam_titulo=16)
    c.caja(270, 40, 860, 690, "#fbfcfe", BORDE, 1.5, 14, discontinua=True)
    c.texto(700, 68, "API REST (Flask) · backend/app", 15, "bold", SECUNDARIO)
    c.bloque(300, 300, 190, 130, "api.py", "Endpoints REST", ["17 rutas · JSON"], tam_titulo=16)
    c.flecha(232, 365, 298, 365)
    comps = [
        ("auth.py", "Autenticación", ["PBKDF2 · tokens · perfiles"]),
        ("etl.py", "Carga y cálculo", ["Validación · fórmulas"]),
        ("kpi.py", "Evaluación", ["Estados · proyección"]),
        ("notificaciones.py", "Alertas", ["Registro · correo SMTP"]),
        ("reportes.py", "Reportes", ["Consolidado · CSV"]),
        ("conectores.py", "Fuentes externas", ["Extracción desde Jira"]),
    ]
    for i, (nombre, rol, det) in enumerate(comps):
        y = 95 + i * 103
        c.bloque(560, y, 260, 88, nombre, rol, det, tam_titulo=15.5)
        c.flecha(492, 365, 558, y + 44)
        c.flecha(822, y + 44, 900, 365)
    c.bloque(902, 300, 200, 130, "db.py", "Acceso a datos", ["Encapsula PostgREST"], AZUL_SUAVE, tam_titulo=16)
    c.cilindro(1170, 260, 200, 210, "PostgreSQL", "Supabase", ["Tablas del modelo"])
    c.flecha(1104, 365, 1168, 365)
    return c


# ------------------------------------------------------------------
# Figura 4 · Flujo funcional
# ------------------------------------------------------------------
def flujo():
    c = Lienzo(1400, 330)
    pasos = [
        ("1", "Carga", ["El analista adjunta el", "archivo CSV o Excel", "del período"]),
        ("2", "Validación", ["Columnas, períodos,", "tipos, duplicados,", "coherencia y atípicos"]),
        ("3", "Cálculo", ["Fórmulas de las fichas", "técnicas (Tablas 11", "a 14) por período"]),
        ("4", "Almacenamiento", ["Resultados y trazabilidad", "de la carga en", "PostgreSQL"]),
        ("5", "Visualización", ["Dashboards, alertas,", "proyección y reportes", "según el perfil"]),
    ]
    ancho, sep = 236, 40
    x0 = (1400 - (5 * ancho + 4 * sep)) / 2
    for i, (n, titulo, det) in enumerate(pasos):
        x = x0 + i * (ancho + sep)
        c.caja(x, 50, ancho, 210, "#ffffff" if i % 2 else AZUL_SUAVE, AZUL, 2, 12)
        c.add(f'<circle cx="{x + ancho / 2}" cy="50" r="26" fill="{AZUL}"/>')
        c.texto(x + ancho / 2, 58, n, 22, "bold", "#ffffff")
        c.texto(x + ancho / 2, 118, titulo, 19, "bold")
        c.lineas(x + ancho / 2, 164, det, 14.5)
        if i < 4:
            c.flecha(x + ancho + 2, 155, x + ancho + sep - 2, 155)
    c.texto(700, 305, "Las alertas y reportes retroalimentan a los responsables de proceso, cerrando el ciclo de mejora continua.",
            14, color=SECUNDARIO, estilo="italic")
    return c


# ------------------------------------------------------------------
# Figura 13 · Arquitectura por capas
# ------------------------------------------------------------------
def capas():
    c = Lienzo(1300, 820)
    capas_ = [
        ("Capa de presentación", "frontend/", ["HTML · CSS · JavaScript · Chart.js",
                                                "Inicio de sesión, seis vistas de análisis, carga y reportes"]),
        ("Capa de aplicación", "backend/app/api.py · auth.py", ["Python · Flask (API REST)",
                                                                "Autenticación, control por perfil y endpoints JSON"]),
        ("Capa de procesamiento", "etl.py · kpi.py · reportes.py · notificaciones.py",
         ["pandas · NumPy", "Validación, cálculo de KPI, estados, proyección, alertas y reportes"]),
        ("Capa de almacenamiento", "db.py · backend/database/migrations", ["PostgreSQL (Supabase)",
                                                                          "Modelo relacional en 3FN, trazabilidad y Row Level Security"]),
    ]
    for i, (titulo, ruta, det) in enumerate(capas_):
        y = 40 + i * 190
        c.caja(60, y, 860, 150, AZUL_SUAVE if i % 2 == 0 else "#ffffff", AZUL, 2, 12)
        c.texto(90, y + 42, titulo, 20, "bold", ancla="start")
        c.texto(890, y + 42, ruta, 13, color=SECUNDARIO, ancla="end")
        c.texto(90, y + 82, det[0], 16, "bold", AZUL, ancla="start")
        c.texto(90, y + 112, det[1], 15, color=SECUNDARIO, ancla="start")
        if i < 3:
            c.flecha(490, y + 152, 490, y + 188, None, doble=True)
    c.texto(560, y + 0, "", 1)
    c.bloque(980, 420, 280, 150, "Fuentes de datos", None, ["Archivos CSV / Excel", "Jira (conector opcional)"],
             GRIS_SUAVE, BORDE, discontinua=True, tam_titulo=17)
    c.flecha(978, 495, 922, 495)
    c.texto(640, 800, "La interfaz no accede directamente a la base de datos: toda solicitud pasa por la API.",
            14, color=SECUNDARIO, estilo="italic")
    return c


# ------------------------------------------------------------------
# Figura 25 · Modelo entidad–relación (conceptual)
# ------------------------------------------------------------------
def entidad(c, x, y, nombre, w=210, h=64, complementaria=False):
    c.caja(x, y, w, h, GRIS_SUAVE if complementaria else AZUL_SUAVE, BORDE if complementaria else AZUL, 2, 8,
           discontinua=complementaria)
    c.texto(x + w / 2, y + h / 2 + 6, nombre, 16, "bold")
    return {"x": x, "y": y, "w": w, "h": h}


def relacion(c, a, lado_a, b, lado_b, card_a, card_b, verbo=None, ex=0, ey=0):
    def punto(e, lado):
        if isinstance(lado, tuple):  # (lado, fracción a lo largo del borde)
            lado, f = lado
        else:
            f = 0.5
        return {"der": (e["x"] + e["w"], e["y"] + e["h"] * f), "izq": (e["x"], e["y"] + e["h"] * f),
                "arr": (e["x"] + e["w"] * f, e["y"]), "aba": (e["x"] + e["w"] * f, e["y"] + e["h"])}[lado]
    (x1, y1), (x2, y2) = punto(a, lado_a), punto(b, lado_b)
    c.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{SECUNDARIO}" stroke-width="1.8"/>')
    for (px, py), (qx, qy), card in (((x1, y1), (x2, y2), card_a), ((x2, y2), (x1, y1), card_b)):
        d = ((qx - px) ** 2 + (qy - py) ** 2) ** 0.5 or 1
        ux, uy = (qx - px) / d, (qy - py) / d
        tx, ty = px + ux * 20 - uy * 13, py + uy * 20 + ux * 13
        c.texto(tx, ty + 5, card, 14, "bold", AZUL)
    if verbo:
        mx, my = (x1 + x2) / 2 + ex, (y1 + y2) / 2 + ey
        ancho = len(verbo) * 7 + 14
        c.add(f'<rect x="{mx - ancho / 2}" y="{my - 12}" width="{ancho}" height="22" rx="4" fill="#ffffff" '
              f'stroke="{BORDE}"/>')
        c.texto(mx, my + 4, verbo, 12.5, color=SECUNDARIO, estilo="italic")


def mer():
    c = Lienzo(1400, 760)
    rol = entidad(c, 60, 80, "Rol")
    usu = entidad(c, 520, 80, "Usuario")
    inc = entidad(c, 1120, 80, "Incidencia", complementaria=True)
    pro = entidad(c, 60, 340, "Proceso_TI")
    fue = entidad(c, 760, 340, "Fuente_Dato")
    noti = entidad(c, 1120, 340, "Notificacion", complementaria=True)
    met = entidad(c, 40, 600, "Meta_KPI", w=180)
    ind = entidad(c, 340, 600, "Indicador_KPI")
    res = entidad(c, 760, 600, "Resultado_KPI")
    relacion(c, rol, "der", usu, "izq", "1", "N", "asigna")
    relacion(c, usu, ("der", 0.3), inc, ("izq", 0.3), "1", "N", "reporta")
    relacion(c, usu, ("aba", 0.2), pro, "arr", "1", "N", "es responsable de", ex=-10)
    relacion(c, usu, ("aba", 0.8), fue, "arr", "1", "N", "realiza la carga", ex=10)
    relacion(c, usu, ("der", 0.8), noti, "arr", "1", "N", "emite", ex=10, ey=-10)
    relacion(c, pro, "aba", ind, ("arr", 0.3), "1", "N", "agrupa")
    relacion(c, fue, "aba", res, "arr", "1", "N", "origina")
    relacion(c, ind, "der", res, "izq", "1", "N", "registra")
    relacion(c, ind, "izq", met, "der", "1", "N", "tiene")
    # Indicador → Notificación, por debajo para no cruzar otras relaciones
    x0, y0, x1 = ind["x"] + ind["w"] / 2, ind["y"] + ind["h"], noti["x"] + noti["w"] / 2
    c.add(f'<path d="M {x0} {y0} L {x0} 720 L {x1} 720 L {x1} {noti["y"] + noti["h"]}" fill="none" '
          f'stroke="{SECUNDARIO}" stroke-width="1.8"/>')
    c.texto(x0 + 14, y0 + 22, "1", 14, "bold", AZUL)
    c.texto(x1 + 14, noti["y"] + noti["h"] + 24, "N", 14, "bold", AZUL)
    c.add(f'<rect x="{(x0 + x1) / 2 - 30}" y="708" width="60" height="22" rx="4" fill="#ffffff" stroke="{BORDE}"/>')
    c.texto((x0 + x1) / 2, 724, "motiva", 12.5, color=SECUNDARIO, estilo="italic")
    c.texto(700, 752, "Cada indicador conserva el historial de sus metas; solo una se encuentra vigente.",
            13, color=SECUNDARIO, estilo="italic")
    c.texto(700, 32, "Entidades del modelo lógico (Tablas 17 a 23) y, en línea discontinua, las tablas complementarias.",
            14, color=SECUNDARIO, estilo="italic")
    return c


# ------------------------------------------------------------------
# Figura 26 · Modelo físico (PostgreSQL)
# ------------------------------------------------------------------
TABLAS = {
    "rol": ["PK id_rol · serial", "nombre_rol · varchar(50) · único", "descripcion · varchar(150)"],
    "usuario": ["PK id_usuario · serial", "nombre_usuario · varchar(100)", "correo · varchar(100) · único",
                "contrasena · varchar(200) · hash", "FK id_rol → rol", "activo · boolean",
                "fecha_creacion · timestamp"],
    "proceso_ti": ["PK id_proceso · serial", "nombre_proceso · varchar(150)", "codigo_proceso · varchar(30) · único",
                   "descripcion · varchar(250)", "responsable · varchar(100)", "estado · varchar(50)",
                   "fecha_actualizacion · date", "critico · boolean", "FK id_usuario → usuario"],
    "fuente_dato": ["PK id_fuente · serial", "nombre_fuente · varchar(100)", "tipo_fuente · varchar(50)",
                    "descripcion · varchar(200)", "fecha_carga · timestamp", "FK id_usuario → usuario",
                    "proceso · varchar(50)", "filas_procesadas · integer", "periodos_cargados · varchar(200)",
                    "advertencias · integer"],
    "indicador_kpi": ["PK id_kpi · serial", "nombre_kpi · varchar(150)", "codigo_kpi · varchar(50) · único",
                      "descripcion · varchar(350)", "formula · varchar(350)", "unidad_medida · varchar(50)",
                      "periodicidad · varchar(50)", "FK id_proceso → proceso_ti", "valor_minimo · numeric(10,2)",
                      "valor_maximo · numeric(10,2)", "meta · numeric(10,2)", "tipo_medicion · smallint",
                      "tipo_grafico · smallint", "estado · varchar(30)", "viable · varchar(5)",
                      "dueno_proceso · varchar(100)", "prioridad_impl · smallint", "fuente_origen · varchar(50)",
                      "observaciones · varchar(350)", "perspectiva · varchar(100)"],
    "meta_kpi": ["PK id_meta · serial", "FK id_kpi → indicador_kpi", "valor_objetivo · numeric(10,2)",
                 "valor_minimo · numeric(10,2)", "valor_maximo · numeric(10,2)", "vigente · boolean"],
    "resultado_kpi": ["PK id_resultado · serial", "FK id_kpi → indicador_kpi", "valor_real · numeric(10,2)",
                      "fecha_registro · date", "periodo · varchar(7)", "FK id_fuente → fuente_dato",
                      "único (id_kpi, periodo)"],
    "notificacion": ["PK id_notificacion · serial", "FK id_kpi → indicador_kpi", "FK id_usuario → usuario",
                     "estado_kpi · varchar(20)", "valor_registrado · numeric(10,2)", "meta_referencia · numeric(10,2)",
                     "destinatario · varchar(150)", "asunto · varchar(200)", "mensaje · varchar(1000)",
                     "canal · varchar(30)", "estado_envio · varchar(30)", "fecha_envio · timestamp"],
    "incidencia": ["PK id_incidencia · serial", "FK id_usuario → usuario", "modulo · varchar(50)",
                   "severidad · varchar(20)", "titulo · varchar(150)", "descripcion · varchar(1000)",
                   "estado · varchar(30)", "fecha_reporte · timestamp", "fecha_cierre · timestamp",
                   "resolucion · varchar(500)"],
}


def tabla(c, x, y, nombre, w=320, complementaria=False):
    filas = TABLAS[nombre]
    alto = 40 + len(filas) * 22 + 10
    c.caja(x, y, w, alto, "#ffffff", BORDE if complementaria else AZUL, 2, 6, discontinua=complementaria)
    c.add(f'<rect x="{x + 1}" y="{y + 1}" width="{w - 2}" height="36" rx="5" '
          f'fill="{GRIS_SUAVE if complementaria else AZUL_SUAVE}"/>')
    c.texto(x + w / 2, y + 25, nombre.upper(), 15, "bold")
    for i, f in enumerate(filas):
        color = AZUL if f.startswith(("PK", "FK")) else (SECUNDARIO if f.startswith("único") else TINTA)
        peso = "bold" if f.startswith("PK") else "normal"
        c.texto(x + 14, y + 60 + i * 22, f, 13, peso, color, ancla="start")
    return {"x": x, "y": y, "w": w, "h": alto}


def fisico():
    c = Lienzo(1460, 1180)
    rol = tabla(c, 30, 30, "rol")
    usu = tabla(c, 30, 170, "usuario")
    inc = tabla(c, 30, 420, "incidencia", complementaria=True)
    pro = tabla(c, 400, 30, "proceso_ti")
    ind = tabla(c, 400, 310, "indicador_kpi")
    met = tabla(c, 400, 870, "meta_kpi")
    fue = tabla(c, 770, 30, "fuente_dato")
    res = tabla(c, 770, 330, "resultado_kpi")
    noti = tabla(c, 1120, 520, "notificacion", w=320, complementaria=True)

    def enlace(puntos):
        d = "M " + " L ".join(f"{x} {y}" for x, y in puntos)
        c.add(f'<path d="{d}" fill="none" stroke="{SECUNDARIO}" stroke-width="1.6" marker-end="url(#punta)"/>')
    # FK → PK (la punta indica la tabla referenciada)
    enlace([(rol["x"] + 160, usu["y"]), (rol["x"] + 160, rol["y"] + rol["h"])])
    enlace([(inc["x"] + 160, inc["y"]), (usu["x"] + 160, usu["y"] + usu["h"])])
    enlace([(pro["x"], pro["y"] + 230), (360, pro["y"] + 230), (360, usu["y"] + 60), (usu["x"] + usu["w"], usu["y"] + 60)])
    enlace([(ind["x"] + 160, ind["y"]), (pro["x"] + 160, pro["y"] + pro["h"])])
    enlace([(met["x"] + 160, met["y"]), (ind["x"] + 160, ind["y"] + ind["h"])])
    enlace([(res["x"], res["y"] + 82), (ind["x"] + ind["w"], res["y"] + 82)])
    enlace([(res["x"] + 160, res["y"]), (fue["x"] + 160, fue["y"] + fue["h"])])
    enlace([(fue["x"] + 60, fue["y"]), (fue["x"] + 60, 14), (378, 14), (378, usu["y"] + 128),
            (usu["x"] + usu["w"], usu["y"] + 128)])
    enlace([(noti["x"], noti["y"] + 82), (1090, noti["y"] + 82), (1090, 790), (ind["x"] + ind["w"], 790)])
    enlace([(noti["x"] + 160, noti["y"] + 410), (noti["x"] + 160, 1120), (14, 1120), (14, usu["y"] + 150),
            (usu["x"], usu["y"] + 150)])
    c.texto(30, 1160, "PK: clave primaria · FK: clave foránea (la flecha apunta a la tabla referenciada) · "
            "Línea discontinua: tablas complementarias (notificaciones e incidencias).", 13.5,
            color=SECUNDARIO, ancla="start", estilo="italic")
    return c


DIAGRAMAS = {
    "fig01_contexto_c1": contexto,
    "fig02_contenedores_c2": contenedores,
    "fig03_componentes_c3": componentes,
    "fig04_flujo_funcional": flujo,
    "fig13_arquitectura_capas": capas,
    "fig25_modelo_entidad_relacion": mer,
    "fig26_modelo_fisico": fisico,
}

with sync_playwright() as p:
    nav = p.chromium.launch(channel="msedge")
    for nombre, fn in DIAGRAMAS.items():
        lienzo = fn()
        svg = lienzo.svg()
        (SALIDA / f"{nombre}.svg").write_text(svg, encoding="utf-8")
        pag = nav.new_page(viewport={"width": lienzo.ancho, "height": lienzo.alto}, device_scale_factor=2)
        pag.set_content(f'<html><body style="margin:0">{svg}</body></html>')
        pag.screenshot(path=str(SALIDA / f"{nombre}.png"))
        pag.close()
        print("  ", nombre)
    nav.close()
