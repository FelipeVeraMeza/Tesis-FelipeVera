"""
Figuras complementarias: salida de pytest, estructura del proyecto y scripts de migración.

Uso:  python extra.py <ruta_proyecto> <salida_pytest.txt> <carpeta_salida>
"""
import html
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

PROYECTO, PYTEST, SALIDA = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])

ESTILO = """
body { margin:0; background:#fff; }
.marco { display:inline-block; border:1px solid #c9d3de; border-radius:8px; overflow:hidden; }
.titulo { background:#eef2f6; color:#33475b; font:600 14px Arial, sans-serif; padding:9px 16px;
          border-bottom:1px solid #c9d3de; }
pre { margin:0; padding:14px 22px; font:14.5px/1.55 Consolas, 'Cascadia Mono', monospace; color:#1d2733; }
.ok { color:#1a7f37; font-weight:700; } .tenue { color:#6a7f8c; } .dir { color:#1f4e9c; font-weight:700; }
.nota { color:#6a7f73; font-style:italic; }
"""


def pagina(titulo, cuerpo_html):
    return (f"<html><head><style>{ESTILO}</style></head><body><div class='marco'>"
            f"<div class='titulo'>{html.escape(titulo)}</div><pre>{cuerpo_html}</pre></div></body></html>")


# --- Salida de pytest -------------------------------------------------
lineas = []
for linea in PYTEST.read_text(encoding="utf-8").splitlines():
    linea = linea.replace(str(PROYECTO).replace("/", "\\"), "…\\Proyecto_KPI").replace(str(PROYECTO), "…/Proyecto_KPI")
    e = html.escape(linea)
    if "passed" in linea:
        e = f"<span class='ok'>{e}</span>"
    elif linea.startswith(("platform", "rootdir", "configfile", "testpaths", "plugins")):
        e = f"<span class='tenue'>{e}</span>"
    lineas.append(e)
salida_pytest = "\n".join(["<span class='tenue'>&gt; python -m pytest</span>"] + lineas)

# --- Estructura del proyecto -------------------------------------------
DESCRIPCION = {
    "backend": "Servidor de aplicación (Python · Flask)",
    "backend/app": "API REST, autenticación, ETL, KPI, alertas y reportes",
    "backend/database/migrations": "Scripts SQL versionados del esquema",
    "backend/scripts": "Utilidades: inicialización, importación y medición",
    "frontend": "Capa de presentación (HTML · CSS · JavaScript)",
    "frontend/css": "Hojas de estilo",
    "frontend/js": "Lógica de la interfaz y cliente de la API",
    "frontend/assets": "Logotipo y recursos gráficos",
    "tests": "Pruebas automatizadas (pytest)",
    "docs": "Documentación, plantillas de carga y evidencias",
    ".github/workflows": "Integración continua (GitHub Actions)",
}
ARCHIVOS = {"backend/app": ["api.py", "auth.py", "config.py", "conectores.py", "db.py", "etl.py", "kpi.py",
                            "notificaciones.py", "reportes.py"],
            "frontend": ["login.html", "dashboard.html"],
            "tests": ["test_api.py", "test_e2e.py", "test_etl.py", "test_kpi.py", "test_seguridad.py"]}


def fila(prefijo, nombre, ruta=None, es_dir=False):
    texto = f"<span class='dir'>{html.escape(nombre)}/</span>" if es_dir else html.escape(nombre)
    nota = DESCRIPCION.get(ruta, "") if ruta else ""
    relleno = " " * max(2, 40 - len(prefijo) - len(nombre) - (1 if es_dir else 0))
    return prefijo + texto + (f"{relleno}<span class='nota'>{html.escape(nota)}</span>" if nota else "")


arbol = [fila("", "Proyecto_KPI", None, True)]
estructura = [
    ("backend", [("app", ARCHIVOS["backend/app"]), ("database/migrations", None), ("scripts", None)]),
    ("frontend", [("css", None), ("js", None), ("assets", None)]),
    ("tests", None),
    ("docs", None),
    (".github/workflows", None),
]
for i, (carpeta, hijos) in enumerate(estructura):
    ultimo = i == len(estructura) - 1
    arbol.append(fila("└── " if ultimo else "├── ", carpeta, carpeta, True))
    base = "    " if ultimo else "│   "
    elementos = []
    if hijos:
        elementos += [("dir", n, a) for n, a in hijos]
    if carpeta in ARCHIVOS:
        elementos += [("arc", a, None) for a in ARCHIVOS[carpeta]]
    for j, (tipo, nombre, archivos) in enumerate(elementos):
        u = j == len(elementos) - 1
        if tipo == "dir":
            arbol.append(fila(base + ("└── " if u else "├── "), nombre, f"{carpeta}/{nombre}", True))
            if archivos:
                for k, a in enumerate(archivos):
                    arbol.append(fila(base + ("    " if u else "│   ") + ("└── " if k == len(archivos) - 1 else "├── "), a))
        else:
            arbol.append(fila(base + ("└── " if u else "├── "), nombre))
arbol += ["├── <span class='tenue'>requirements.txt · Procfile · railway.json · pytest.ini</span>",
          "└── <span class='tenue'>README.md · .env.ejemplo</span>"]

# --- Scripts de migración ---------------------------------------------
MIGRACIONES = [
    ("01_esquema.sql", "Siete tablas del modelo lógico, claves e índices"),
    ("02_datos_iniciales.sql", "Roles, usuarios, procesos críticos e indicadores"),
    ("03_seguridad_rls.sql", "Row Level Security y revocación de privilegios"),
    ("04_ampliacion_catalogo.sql", "Procesos críticos y perspectiva de los indicadores"),
    ("05_notificaciones.sql", "Tabla Notificacion (alertas emitidas)"),
    ("06_incidencias.sql", "Tabla Incidencia (registro de incidencias técnicas)"),
    ("07_trazabilidad_cargas.sql", "Metadatos de cada carga en Fuente_Dato"),
]
carpeta_mig = PROYECTO / "backend" / "database" / "migrations"
filas_mig = ["<span class='tenue'>&gt; python backend/scripts/init_db.py</span>", ""]
for nombre, desc in MIGRACIONES:
    lineas_sql = len((carpeta_mig / nombre).read_text(encoding="utf-8").splitlines())
    filas_mig.append(f"{html.escape(nombre):30}<span class='tenue'>{lineas_sql:>4} líneas</span>   "
                     f"<span class='nota'>{html.escape(desc)}</span>")

FIGURAS = {
    "fig_pytest": ("Ejecución de la batería de pruebas automatizadas", salida_pytest),
    "fig19_estructura": ("Estructura de directorios del proyecto", "\n".join(arbol)),
    "fig29_migraciones": ("backend/database/migrations", "\n".join(filas_mig)),
}
with sync_playwright() as p:
    nav = p.chromium.launch(channel="msedge")
    for nombre, (titulo, cuerpo) in FIGURAS.items():
        pag = nav.new_page(viewport={"width": 1500, "height": 900}, device_scale_factor=2)
        pag.set_content(pagina(titulo, cuerpo))
        pag.locator(".marco").screenshot(path=str(SALIDA / f"{nombre}.png"))
        pag.close()
        print("  ", nombre)
    nav.close()
