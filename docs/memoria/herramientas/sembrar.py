"""
Carga inicial de la base local: roles, usuarios, los cuatro procesos críticos
y los once indicadores con las fichas técnicas de alinear_catalogo.FICHAS.

Uso:  python sembrar.py <ruta_proyecto>   (con SUPABASE_URL apuntando al sustituto)
"""
import sys
import unicodedata
from pathlib import Path

PROYECTO = Path(sys.argv[1])
sys.path.insert(0, str(PROYECTO / "backend"))
sys.path.insert(0, str(PROYECTO / "backend" / "scripts"))

from app import auth, db  # noqa: E402
from alinear_catalogo import FICHAS  # noqa: E402


def normalizar(t):
    return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(c) != "Mn")


if db.seleccionar("rol", {"select": "id_rol"}):
    print("La base local ya tiene datos; no se vuelve a sembrar.")
    sys.exit(0)

roles = db.insertar("rol", [
    {"nombre_rol": "Gerente", "descripcion": "Vista ejecutiva consolidada de todos los procesos de TI"},
    {"nombre_rol": "Lider", "descripcion": "Dashboards de cumplimiento y tendencias de sus procesos"},
    {"nombre_rol": "Analista", "descripcion": "Carga de archivos, validación de datos y revisión de KPI"},
    {"nombre_rol": "Administrador", "descripcion": "Gestión técnica del sistema y de la base de datos"},
])
id_rol = {r["nombre_rol"]: r["id_rol"] for r in roles}
clave = auth.cifrar_contrasena("1234")
db.insertar("usuario", [
    {"nombre_usuario": "Gerente de TI", "correo": "gerente@horizonte.cl", "contrasena": clave, "id_rol": id_rol["Gerente"]},
    {"nombre_usuario": "Líder de Proceso", "correo": "lider@horizonte.cl", "contrasena": clave, "id_rol": id_rol["Lider"]},
    {"nombre_usuario": "Analista de Proceso", "correo": "analista@horizonte.cl", "contrasena": clave, "id_rol": id_rol["Analista"]},
    {"nombre_usuario": "Administrador TI", "correo": "admin@horizonte.cl", "contrasena": clave, "id_rol": id_rol["Administrador"]},
])

procesos = db.insertar("proceso_ti", [
    {"nombre_proceso": "Gestión de Cambios TI", "codigo_proceso": "cambios", "responsable": "Líder de Cambios",
     "descripcion": "Control de solicitudes de cambio sobre los servicios de TI", "id_usuario": 2, "critico": True},
    {"nombre_proceso": "Gestión de Incidentes TI", "codigo_proceso": "incidentes", "responsable": "Líder de Incidentes",
     "descripcion": "Restauración de servicios afectados por interrupciones no planificadas", "id_usuario": 2, "critico": True},
    {"nombre_proceso": "Gestión de Requerimientos TI", "codigo_proceso": "requerimientos", "responsable": "Líder de Requerimientos",
     "descripcion": "Atención de solicitudes de servicio de los usuarios internos", "id_usuario": 2, "critico": True},
    {"nombre_proceso": "Gestión de la Demanda TI", "codigo_proceso": "demanda", "responsable": "Subgerente Desarrollo TI",
     "descripcion": "Recepción, evaluación y priorización de iniciativas tecnológicas", "id_usuario": 2, "critico": True},
])
id_proc = {p["codigo_proceso"]: p["id_proceso"] for p in procesos}


# Código ETL de cada indicador (02_datos_iniciales.sql) asociado a su clave en FICHAS
CODIGOS = [
    ("tasa de aceptacion de cambios", "cam_tasa_aceptacion", "cambios"),
    ("porcentaje de cambios urgentes", "cam_urgentes", "cambios"),
    ("cambios con vuelta atras", "cam_vuelta_atras", "cambios"),
    ("errores en la certificacion", "cam_error_certificacion", "cambios"),
]
restantes = [k for k in FICHAS if k not in {c[0] for c in CODIGOS}]
otros = {
    "requerimientos rechazados": ("req_rechazados", "requerimientos"),
    "tiempo medio de resolucion": ("req_tiempo_medio", "requerimientos"),
    "resolucion dentro de sla": ("req_sla", "requerimientos"),
    "tiempo de resolucion de incidente": ("inc_tiempo_resolucion", "incidentes"),
    "capacidad de cierre": ("inc_capacidad_cierre", "incidentes"),
    "tiempo de ciclo": ("dem_tiempo_ciclo", "demanda"),
    "evaluadas dentro de sla": ("dem_sla_evaluacion", "demanda"),
}
for clave_ficha in restantes:
    codigo, proceso = next(v for k, v in otros.items() if k in normalizar(clave_ficha + " " + FICHAS[clave_ficha]["nombre_kpi"]))
    CODIGOS.append((clave_ficha, codigo, proceso))

registros = []
for clave_ficha, codigo, proceso in CODIGOS:
    ficha = FICHAS[clave_ficha]
    registros.append({**ficha, "codigo_kpi": codigo, "id_proceso": id_proc[proceso], "estado": "Implementado",
                      "viable": "Si", "tipo_grafico": 2, "fuente_origen": "Jira",
                      "dueno_proceso": next(p["responsable"] for p in procesos if p["codigo_proceso"] == proceso)})
kpis = db.insertar("indicador_kpi", registros)
db.insertar("meta_kpi", [{"id_kpi": k["id_kpi"], "valor_objetivo": k["meta"], "valor_minimo": k["valor_minimo"],
                          "valor_maximo": k["valor_maximo"]} for k in kpis])
print(f"Sembrado: {len(roles)} roles, 4 usuarios, {len(procesos)} procesos, {len(kpis)} indicadores.")
for k in kpis:
    print(f"  {k['codigo_kpi']:26} {k['nombre_kpi'][:45]:47} meta {k['meta']}")
