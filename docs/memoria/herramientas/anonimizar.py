"""Reemplaza los nombres de personas del levantamiento por el cargo del responsable."""
import sqlite3
import sys

con = sqlite3.connect(sys.argv[1])
CARGOS = {"cambios": "Gestor de Cambios TI", "incidentes": "Gestor de Incidentes",
          "requerimientos": "Líder de Requerimientos", "demanda": "Gestor de Demanda"}
for id_proceso, codigo, critico in con.execute("select id_proceso, codigo_proceso, critico from proceso_ti").fetchall():
    cargo = next((v for k, v in CARGOS.items() if k in (codigo or "")), None) if critico else None
    cargo = cargo or "Responsable del proceso"
    con.execute("update proceso_ti set responsable=? where id_proceso=?", (cargo, id_proceso))
    con.execute("update indicador_kpi set dueno_proceso=? where id_proceso=?", (cargo, id_proceso))
con.commit()
print("Responsables anonimizados:", con.execute("select count(*) from indicador_kpi").fetchone()[0], "indicadores")
