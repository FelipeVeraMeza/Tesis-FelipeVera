"""
Sustituto local de la API REST de Supabase (PostgREST) sobre SQLite.

Solo para pruebas en localhost mientras el proyecto de Supabase no está
disponible. Implementa el subconjunto que usa el backend: select con
columnas y embebidos de un nivel, filtros eq/neq/gt/lt/gte/lte/in, order,
limit, insert, upsert (merge-duplicates), patch y delete.

Uso:  python supabase_local.py <ruta_bd.sqlite> [puerto]
"""
import json
import re
import sqlite3
import sys
from datetime import datetime

from flask import Flask, request, Response

RUTA = sys.argv[1]
PUERTO = int(sys.argv[2]) if len(sys.argv) > 2 else 54321

PK = {
    "rol": "id_rol", "usuario": "id_usuario", "proceso_ti": "id_proceso",
    "fuente_dato": "id_fuente", "indicador_kpi": "id_kpi", "meta_kpi": "id_meta",
    "resultado_kpi": "id_resultado", "notificacion": "id_notificacion",
    "incidencia": "id_incidencia",
}
BOOLEANOS = {"activo", "critico", "vigente"}

ESQUEMA = """
CREATE TABLE IF NOT EXISTS rol (id_rol INTEGER PRIMARY KEY AUTOINCREMENT, nombre_rol TEXT NOT NULL UNIQUE, descripcion TEXT);
CREATE TABLE IF NOT EXISTS usuario (id_usuario INTEGER PRIMARY KEY AUTOINCREMENT, nombre_usuario TEXT NOT NULL,
  correo TEXT NOT NULL UNIQUE, contrasena TEXT NOT NULL, id_rol INTEGER NOT NULL REFERENCES rol(id_rol),
  activo INTEGER NOT NULL DEFAULT 1, fecha_creacion TEXT);
CREATE TABLE IF NOT EXISTS proceso_ti (id_proceso INTEGER PRIMARY KEY AUTOINCREMENT, nombre_proceso TEXT NOT NULL,
  codigo_proceso TEXT NOT NULL UNIQUE, descripcion TEXT, responsable TEXT, estado TEXT NOT NULL DEFAULT 'Activo',
  fecha_actualizacion TEXT, id_usuario INTEGER, critico INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS fuente_dato (id_fuente INTEGER PRIMARY KEY AUTOINCREMENT, nombre_fuente TEXT NOT NULL,
  tipo_fuente TEXT NOT NULL, descripcion TEXT, fecha_carga TEXT, id_usuario INTEGER, proceso TEXT,
  filas_procesadas INTEGER, periodos_cargados TEXT, advertencias INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS indicador_kpi (id_kpi INTEGER PRIMARY KEY AUTOINCREMENT, nombre_kpi TEXT NOT NULL,
  codigo_kpi TEXT NOT NULL UNIQUE, descripcion TEXT, formula TEXT, unidad_medida TEXT, periodicidad TEXT DEFAULT 'Mensual',
  id_proceso INTEGER NOT NULL, valor_minimo REAL, valor_maximo REAL, meta REAL, tipo_medicion INTEGER NOT NULL DEFAULT 1,
  tipo_grafico INTEGER NOT NULL DEFAULT 1, estado TEXT NOT NULL DEFAULT 'Activo', viable TEXT DEFAULT 'Si',
  dueno_proceso TEXT, prioridad_impl INTEGER, fuente_origen TEXT, observaciones TEXT, perspectiva TEXT);
CREATE TABLE IF NOT EXISTS meta_kpi (id_meta INTEGER PRIMARY KEY AUTOINCREMENT, id_kpi INTEGER NOT NULL,
  valor_objetivo REAL NOT NULL, valor_minimo REAL, valor_maximo REAL, vigente INTEGER NOT NULL DEFAULT 1);
CREATE TABLE IF NOT EXISTS resultado_kpi (id_resultado INTEGER PRIMARY KEY AUTOINCREMENT, id_kpi INTEGER NOT NULL,
  valor_real REAL NOT NULL, fecha_registro TEXT NOT NULL, periodo TEXT NOT NULL, id_fuente INTEGER,
  UNIQUE (id_kpi, periodo));
CREATE TABLE IF NOT EXISTS notificacion (id_notificacion INTEGER PRIMARY KEY AUTOINCREMENT, id_kpi INTEGER NOT NULL,
  id_usuario INTEGER, estado_kpi TEXT NOT NULL, valor_registrado REAL, meta_referencia REAL, destinatario TEXT NOT NULL,
  asunto TEXT NOT NULL, mensaje TEXT, canal TEXT NOT NULL DEFAULT 'Simulado', estado_envio TEXT NOT NULL DEFAULT 'Registrada',
  fecha_envio TEXT);
CREATE TABLE IF NOT EXISTS incidencia (id_incidencia INTEGER PRIMARY KEY AUTOINCREMENT, id_usuario INTEGER,
  modulo TEXT NOT NULL, severidad TEXT NOT NULL DEFAULT 'Media', titulo TEXT NOT NULL, descripcion TEXT NOT NULL,
  estado TEXT NOT NULL DEFAULT 'Abierta', fecha_reporte TEXT, fecha_cierre TEXT, resolucion TEXT);
"""
MARCAS_TIEMPO = {"usuario": "fecha_creacion", "fuente_dato": "fecha_carga",
                 "notificacion": "fecha_envio", "incidencia": "fecha_reporte"}

app = Flask(__name__)


def conexion():
    con = sqlite3.connect(RUTA)
    con.row_factory = sqlite3.Row
    return con


with conexion() as _c:
    _c.executescript(ESQUEMA)


def respuesta(datos, estado=200):
    return Response(json.dumps(datos, ensure_ascii=False, default=str), status=estado,
                    mimetype="application/json")


def fila_a_dict(fila):
    d = dict(fila)
    for k in d:
        if k in BOOLEANOS and d[k] is not None:
            d[k] = bool(d[k])
    return d


OPERADORES = {"eq": "=", "neq": "!=", "gt": ">", "lt": "<", "gte": ">=", "lte": "<="}
RESERVADOS = {"select", "order", "limit", "offset", "on_conflict"}


def clausula_where(args):
    partes, valores = [], []
    for col, expr in args.items(multi=True):
        if col in RESERVADOS:
            continue
        op, _, val = expr.partition(".")
        if op == "in":
            items = [v.strip().strip('"') for v in val.strip("()").split(",") if v.strip()]
            partes.append(f'"{col}" IN ({",".join("?" * len(items))})')
            valores.extend(items)
        elif op == "is":
            partes.append(f'"{col}" IS NULL' if val == "null" else f'"{col}" = ?')
            if val != "null":
                valores.append(1 if val == "true" else 0)
        elif op in OPERADORES:
            if val in ("true", "false") and col in BOOLEANOS:
                val = 1 if val == "true" else 0
            partes.append(f'"{col}" {OPERADORES[op]} ?')
            valores.append(val)
    return (" WHERE " + " AND ".join(partes)) if partes else "", valores


def separar_select(texto):
    """Divide 'a,b,tabla(c,d)' respetando paréntesis."""
    piezas, nivel, actual = [], 0, ""
    for ch in texto:
        if ch == "(":
            nivel += 1
        elif ch == ")":
            nivel -= 1
        if ch == "," and nivel == 0:
            piezas.append(actual.strip())
            actual = ""
        else:
            actual += ch
    if actual.strip():
        piezas.append(actual.strip())
    return piezas


@app.get("/rest/v1/")
def raiz():
    return respuesta({"swagger": "2.0", "info": {"title": "supabase-local"}})


@app.get("/rest/v1/<tabla>")
def seleccionar(tabla):
    if tabla not in PK:
        return respuesta({"message": f"relation {tabla} does not exist"}, 404)
    piezas = separar_select(request.args.get("select", "*"))
    columnas = [p for p in piezas if "(" not in p]
    embebidos = [p for p in piezas if "(" in p]
    sql_cols = "*" if (not columnas or "*" in columnas) else ",".join(f'"{c}"' for c in columnas)
    where, valores = clausula_where(request.args)
    sql = f"SELECT {sql_cols} FROM {tabla}{where}"
    if "order" in request.args:
        ords = []
        for o in request.args["order"].split(","):
            col, *mods = o.split(".")
            ords.append(f'"{col}" {"DESC" if "desc" in mods else "ASC"}')
        sql += " ORDER BY " + ", ".join(ords)
    if "limit" in request.args:
        sql += f" LIMIT {int(request.args['limit'])}"
    with conexion() as con:
        filas = [fila_a_dict(f) for f in con.execute(sql, valores)]
        if embebidos:
            completos = {f[PK[tabla]]: dict(f) for f in con.execute(f"SELECT * FROM {tabla}")}
            for f in filas:
                base = completos.get(f.get(PK[tabla]), f)
                for emb in embebidos:
                    nombre, cols = emb[:-1].split("(", 1)
                    fk = PK[nombre]
                    ref = con.execute(f"SELECT * FROM {nombre} WHERE {fk} = ?", (base.get(fk),)).fetchone()
                    if ref is None:
                        f[nombre] = None
                    else:
                        r = fila_a_dict(ref)
                        f[nombre] = r if cols.strip() == "*" else {c: r.get(c) for c in cols.split(",")}
    return respuesta(filas)


def insertar_filas(tabla, registros, upsert_en=None):
    ahora = datetime.now().isoformat(timespec="seconds")
    salida = []
    with conexion() as con:
        for reg in registros:
            reg = dict(reg)
            if tabla in MARCAS_TIEMPO and not reg.get(MARCAS_TIEMPO[tabla]):
                reg[MARCAS_TIEMPO[tabla]] = ahora
            if tabla == "proceso_ti" and not reg.get("fecha_actualizacion"):
                reg["fecha_actualizacion"] = ahora[:10]
            for k, v in list(reg.items()):
                if isinstance(v, bool):
                    reg[k] = int(v)
                elif isinstance(v, (dict, list)):
                    reg[k] = json.dumps(v)
            cols = list(reg)
            sql = f'INSERT INTO {tabla} ({",".join(cols)}) VALUES ({",".join("?" * len(cols))})'
            if upsert_en:
                claves = [c.strip() for c in upsert_en.split(",")]
                actual = [c for c in cols if c not in claves]
                sql += f' ON CONFLICT ({",".join(claves)}) DO UPDATE SET ' + ",".join(
                    f"{c}=excluded.{c}" for c in actual)
                cur = con.execute(sql, [reg[c] for c in cols])
                cond = " AND ".join(f"{c} = ?" for c in claves)
                fila = con.execute(f"SELECT * FROM {tabla} WHERE {cond}", [reg[c] for c in claves]).fetchone()
            else:
                cur = con.execute(sql, [reg[c] for c in cols])
                fila = con.execute(f"SELECT * FROM {tabla} WHERE rowid = ?", (cur.lastrowid,)).fetchone()
            salida.append(fila_a_dict(fila))
    return salida


@app.post("/rest/v1/<tabla>")
def insertar(tabla):
    datos = request.get_json(force=True)
    registros = datos if isinstance(datos, list) else [datos]
    preferencia = request.headers.get("Prefer", "")
    upsert_en = request.args.get("on_conflict") if "merge-duplicates" in preferencia else None
    try:
        filas = insertar_filas(tabla, registros, upsert_en)
    except sqlite3.Error as exc:
        return respuesta({"message": str(exc)}, 409)
    return respuesta(filas, 201)


@app.patch("/rest/v1/<tabla>")
def actualizar(tabla):
    datos = request.get_json(force=True)
    where, valores = clausula_where(request.args)
    sets = ",".join(f'"{c}" = ?' for c in datos)
    vals = [int(v) if isinstance(v, bool) else v for v in datos.values()]
    with conexion() as con:
        con.execute(f"UPDATE {tabla} SET {sets}{where}", vals + valores)
    return respuesta([], 204)


@app.delete("/rest/v1/<tabla>")
def eliminar(tabla):
    where, valores = clausula_where(request.args)
    with conexion() as con:
        con.execute(f"DELETE FROM {tabla}{where}", valores)
    return respuesta([], 204)


@app.post("/rest/v1/rpc/<funcion>")
def rpc(funcion):
    return respuesta({"message": "RPC no disponible en el entorno local"}, 404)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=PUERTO, debug=False)
