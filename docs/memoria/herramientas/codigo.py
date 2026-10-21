"""
Fragmentos de código del proyecto, rasterizados como figuras.

Uso:  python codigo.py <ruta_proyecto> <json_kpis> <carpeta_salida>
"""
import html
import json
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

PROYECTO, JSON_KPIS, SALIDA = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
SALIDA.mkdir(parents=True, exist_ok=True)


def lineas(ruta, desde, hasta):
    texto = (PROYECTO / ruta).read_text(encoding="utf-8").splitlines()
    return list(enumerate(texto[desde - 1:hasta], start=desde))


def colorear(linea, lenguaje):
    s = html.escape(linea)
    marca = "--" if lenguaje == "sql" else "#"
    if lenguaje in ("sql", "python"):
        i = s.find(marca)
        if lenguaje == "python" and '"""' in s:
            return f'<span class="com">{s}</span>'
        if i >= 0:
            return s[:i] + f'<span class="com">{s[i:]}</span>'
    if lenguaje == "json":
        s = re.sub(r'(&quot;[^&]*?&quot;)(\s*:)', r'<span class="cla">\1</span>\2', s)
    palabras = {"sql": r"\b(CREATE|TABLE|ALTER|ENABLE|FORCE|ROW|LEVEL|SECURITY|PRIMARY|KEY|REFERENCES|NOT|NULL|"
                       r"DEFAULT|UNIQUE|CONSTRAINT|ON|DELETE|CASCADE|SERIAL|INTEGER|NUMERIC|VARCHAR|DATE|"
                       r"SMALLINT|BOOLEAN|TRUE|REVOKE|ALL|FROM)\b",
                "python": r"\b(def|return|import|from|if|raise|class|None)\b"}.get(lenguaje)
    if palabras:
        s = re.sub(palabras, r'<span class="pal">\1</span>', s)
    return s


def pagina(titulo, filas, lenguaje):
    cuerpo = "".join(
        f'<tr><td class="num">{n if n is not None else ""}</td><td class="cod">{colorear(t, lenguaje) or "&nbsp;"}</td></tr>'
        for n, t in filas)
    return f"""<html><head><style>
      body {{ margin:0; background:#fff; font-family: Consolas, 'Cascadia Mono', monospace; }}
      .marco {{ display:inline-block; border:1px solid #c9d3de; border-radius:8px; overflow:hidden; margin:0; }}
      .titulo {{ background:#eef2f6; color:#33475b; font: 600 14px Arial, sans-serif; padding:9px 16px;
                 border-bottom:1px solid #c9d3de; }}
      table {{ border-collapse:collapse; font-size:14.5px; line-height:1.5; }}
      td.num {{ color:#8a99a8; text-align:right; padding:0 12px 0 16px; user-select:none; background:#fafbfc; }}
      td.cod {{ white-space:pre; padding:0 24px 0 12px; color:#1d2733; }}
      tr:first-child td {{ padding-top:10px; }} tr:last-child td {{ padding-bottom:10px; }}
      .com {{ color:#6a7f73; font-style:italic; }} .pal {{ color:#1f4e9c; font-weight:600; }}
      .cla {{ color:#7a3e9d; }}
    </style></head><body><div class="marco"><div class="titulo">{html.escape(titulo)}</div>
    <table>{cuerpo}</table></div></body></html>"""


kpi = json.loads(JSON_KPIS.read_text(encoding="utf-8"))[0]
kpi["historico"] = kpi["historico"][-2:]
CAMPOS = ["nombre", "proceso_nombre", "unidad", "valor", "meta", "tipo_medicion", "estado", "cumplimiento",
          "proyeccion", "analisis", "historico"]
kpi = {c: kpi[c] for c in CAMPOS}
kpi["analisis"] = {c: kpi["analisis"][c] for c in ("direccion", "r2", "confiabilidad")}
extracto = json.dumps(kpi, ensure_ascii=False, indent=2).splitlines()
extracto = [(None, l) for l in ["// GET /api/kpis?proceso=cambios  (extracto de un indicador)"] + extracto]

FIGURAS = {
    "fig27_seguridad_rls": ("backend/database/migrations/03_seguridad_rls.sql",
                            lineas("backend/database/migrations/03_seguridad_rls.sql", 27, 49), "sql"),
    "fig28_esquema_sql": ("backend/database/migrations/01_esquema.sql",
                          lineas("backend/database/migrations/01_esquema.sql", 63, 111), "sql"),
    "fig30_acceso_datos": ("backend/app/db.py", lineas("backend/app/db.py", 17, 47), "python"),
    "fig31_respuesta_api": ("Respuesta del endpoint /api/kpis (JSON)", extracto, "json"),
}

with sync_playwright() as p:
    nav = p.chromium.launch(channel="msedge")
    for nombre, (titulo, filas, lenguaje) in FIGURAS.items():
        pag = nav.new_page(viewport={"width": 1400, "height": 800}, device_scale_factor=2)
        pag.set_content(pagina(titulo, filas, lenguaje))
        pag.locator(".marco").screenshot(path=str(SALIDA / f"{nombre}.png"))
        pag.close()
        print("  ", nombre)
    nav.close()
