# Revisión de la memoria frente al sistema

Revisión de `100%-ICCI-Felipe Vera.docx` contrastada con el código, la base de
datos y la planilla institucional `KPIs_TI_Procesos_v2.xlsx` (octubre de 2026).

## Archivos

| Archivo | Para qué sirve |
|---|---|
| `100%-ICCI-Felipe Vera (versión final).docx` | **Documento de trabajo.** Todos los cambios ya aplicados y un comentario en cada lugar modificado, con el motivo y el texto anterior (`CAMBIO…`, `AGREGADO…`). Los comentarios `PENDIENTE…` marcan lo que falta. |
| `100%-ICCI-Felipe Vera (revisado).docx` | Respaldo con control de cambios: cada corrección se puede aceptar o rechazar. |
| `100%-ICCI-Felipe Vera (versión final).pdf` | Vista final, sin comentarios (131 páginas). |
| `docs/memoria/figuras/`, `docs/memoria/capturas/` | Diagramas, fragmentos de código y capturas usadas en la memoria. |
| `docs/memoria/herramientas/` | Scripts para regenerar figuras y capturas, y para ejecutar el sistema en local sin Supabase. |

El original no se modificó. Para limpiar los comentarios de cambio cuando ya
no los necesites: en Word, **Revisar → Eliminar → Eliminar todos los
comentarios** (hazlo después de resolver los `PENDIENTE`).

---

## 1. Qué se corrigió

**Coherencia con el sistema**
- Oracle XE → PostgreSQL (Supabase) en todo el documento, con la justificación del cambio; tipos de datos de las Tablas 17 a 23.
- Datos reales frente a simulados: 44 mediciones efectivas (Jira); en el alcance, 36 mediciones en 6 de los 11 indicadores; los otros 5 son simulados. Se declara en la implementación, en las limitaciones y en las conclusiones.
- Metas «TBD» de las Tablas 11 a 14; cuatro perfiles de usuario; backend modular; ETL, correo SMTP y conector con Jira tal como están implementados; arquitectura unificada en cuatro capas.
- Incoherencias internas: «entrevistas simuladas» (Tabla 2) frente a la Metodología; roles de Incidentes y de Requerimientos copiados desde otros procesos; notas «en conjunto con recursos humanos»; «Actualmente» en la etapa del prototipo; «tiempo real» frente a la limitación de latencia.

**Contenido nuevo**
- Resumen y Abstract, con palabras clave; Glosario; Anexos A (instrumento de juicio de expertos), B (formato de carga) y C (servicios de la API).
- Sección «Interfaz final del sistema» con 11 capturas (Figuras 35 a 45), reportes (RF6) e incidencias (RF8).
- Capítulo 8, «Pruebas y validación»: 201 pruebas (Tabla 24 y Figura 46), rendimiento (Tabla 25) y trazabilidad de requisitos (Tablas 26 y 27).
- Factibilidad económica con cifras (Power BI Pro, USD 14 por usuario al mes) y respuesta explícita a la pregunta de investigación.

**Figuras**
- Rehechas: C1, C2, C3, flujo, capas, modelo entidad–relación y modelo físico (el diagrama de clases anterior tenía errores graves); estructura de directorios (Figura 19).
- Las capturas de Oracle (Figuras 27 a 31) se reemplazaron por código real; las de la interfaz antigua (32 a 34), por capturas actuales.
- Todas las leyendas quedan en la misma página que su figura o tabla.

**APA y bibliografía**
- Se eliminaron **8 referencias que no existen o no se pudieron verificar** (Zhao, 2021; Sun, 2023; Harris, M., 2021; Rodríguez y Salinas, 2022; Rodríguez et al., 2021; IDC, 2023; Gartner, 2022; Eckerson, 2021) y una ajena al tema (Marquis y Huston, enfermería). Las citadas en el texto (Zhao y Gartner) se reemplazaron por fuentes verificables.
- Corregidas: Padilla et al. (2018; la de 2020 no existe con ese título), Sarikaya et al. (2019), Watson (2009), Munzner (2014).
- Todas las referencias de la lista quedaron citadas en el texto, con el formato del documento: «(Autor, año)», «y» entre dos autores y «et al.» desde tres.
- Se agregaron 14 referencias (ISO/IEC 25010, Ley 21.719, Flask, PostgreSQL, dos de Supabase, Chart.js, pytest, GitHub Actions, Fielding, Leys et al., Montgomery et al., Moriarty et al. y Klensin) y se reubicaron 2 en orden alfabético (Martins, Raeburn), con títulos y revistas en cursiva y fechas en español.

**Redacción**
- Párrafos de apertura reescritos de forma más directa; «garantiza» bajó de 31 a 15 usos y se redujeron «integral» y «fundamental».
- Erratas: «información.El», «PowerBI», «semi-automatizado», «multi-entidad», «historial histórico», «Fuente_Dato002E», «no cumplía», «organiación», entre otras.

---

## 2. Pendiente (solo tú puedes resolverlo)

| Prioridad | Pendiente |
|---|---|
| **Alta** | **Juicio de expertos** (objetivo 7): aplicar el instrumento del Anexo A a 2 o 3 expertos y reportar los resultados en la sección 8. |
| **Alta** | **Origen de las metas** de las Tablas 11 a 14: indicar quién las definió. |
| **Alta** | **Reactivar Supabase** (el dominio del proyecto ya no existe) o crear uno nuevo, y reimportar la planilla para que la base no tenga nombres de personas. |
| Media | **Cronograma**: hay duraciones que no cuadran con sus fechas, un vacío entre octubre y noviembre, y falta el trabajo de 2026. |
| Media | Valorizar las 560 HH en pesos chilenos (factibilidad económica). |
| Baja | Año de la portada (2025); límite de palabras del Resumen según la Escuela; mover a un anexo las figuras de instalación de VS Code (16 a 21). |

---

## 3. Cambios en el proyecto para mantener la coherencia

| Archivo | Cambio |
|---|---|
| `backend/scripts/importar_excel.py` | Registra el cargo del responsable, no el nombre de la persona |
| `frontend/css/dashboard.css` | El encabezado de las tablas ya no tapa la primera fila |
| `tests/test_e2e.py` | La limpieza borra también el registro de la carga de prueba |
| `README.md` | Cifras, rendimiento, perfiles y advertencia sobre las plantillas |

Las 201 pruebas siguen aprobadas.

---

## 4. Para la defensa

- Supabase en el plan gratuito se suspende tras 7 días sin uso: reactívalo unos días antes.
- No cargues `docs/plantillas/*.csv` en la base real: usan los períodos 2025-01 a 2025-06 y reemplazan las mediciones efectivas.
- En pantallas angostas el encabezado se monta sobre las pestañas (RNF5, declarado «Parcial»).
- **Preguntas probables:**
  - ¿Por qué PostgreSQL y no Oracle?
  - ¿Cuántos datos son reales?
  - ¿Dónde está el juicio de expertos?
  - ¿Por qué la vista Tendencias muestra «estable» con R² = 0,72?
  - ¿Por qué un proceso con 96 % aparece en rojo? El color depende de cuántos indicadores están en alerta, no del porcentaje.

## 5. Probar en local sin Supabase

```bash
cd docs/memoria/herramientas
python supabase_local.py kpi_local.sqlite 54321          # terminal 1
bash reconstruir.sh                                      # terminal 2
SUPABASE_URL=http://127.0.0.1:54321 python ../../../backend/run.py
```
