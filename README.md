# Sistema de Seguimiento y Visualización de KPIs

**AFP Horizonte — Gerencia de Tecnologías de la Información**

Prototipo funcional desarrollado como proyecto de título. Automatiza la carga,
el cálculo y la visualización de los indicadores clave de desempeño (KPI) de los
cuatro procesos críticos de la Gerencia de TI.

---

## Catálogo de indicadores

El sistema opera sobre el levantamiento realizado en la Gerencia de TI,
importado desde la planilla institucional `KPIs_TI_Procesos_v2.xlsx`:

| | Cantidad |
|---|---|
| Procesos identificados | 21 (4 definidos como críticos) |
| Indicadores catalogados | 44 |
| Indicadores viables de medir | 9 |
| Indicadores con medición registrada | 8 |
| Resultados históricos | 44 (septiembre 2024 a marzo 2025) |

Los cuatro procesos críticos, que constituyen el alcance del proyecto, son
Gestión de Cambios TI, Gestión de Incidentes TI, Gestión de Requerimientos TI y
Gestión de la Demanda TI. El panel ejecutivo los presenta en primer lugar y el
resto del catálogo queda disponible en el selector de procesos.

La distinción entre indicadores medidos y no medidos se conserva: el sistema
informa la cobertura de cada proceso en lugar de asumir un valor cero para lo
que aún no se implementa.

**Cobertura de los procesos críticos:** 6 de los 11 indicadores definidos
cuentan con mediciones efectivas en el levantamiento (36 mediciones). Los otros
5 —los dos de Gestión de la Demanda, *Capacidad de cierre de incidentes*,
*Cantidad de requerimientos rechazados* y *Porcentaje de resolución dentro de
SLA*— están definidos en las fichas técnicas y el sistema los calcula, pero la
planilla no registra valores para ellos; sus series son simuladas.

Los nombres de los dueños de proceso que trae la planilla no se importan: el
sistema registra el cargo del responsable, para resguardar la identidad de los
funcionarios.

Las fórmulas de cálculo corresponden a las fichas técnicas documentadas en las
Tablas 11 a 14 de la memoria.

### Origen de los datos

| Origen | Mediciones | Período |
|---|---:|---|
| Levantamiento institucional (fuente Jira) | 44 | sept 2024 – mar 2025 |
| Generadas para demostración | 239 | sept 2024 – sept 2026 |

Las mediciones efectivas provienen de la planilla del levantamiento, cuya
fuente primaria es **Jira**. Las metas expresadas como proporción (0 a 1) se
convierten a porcentaje al importarse, para mantener la coherencia con las
fichas técnicas.

Las mediciones generadas completan los períodos posteriores a marzo de 2025 y
los indicadores del alcance que la planilla no registra, de modo que el sistema
pueda demostrarse sobre una serie extensa. Se almacenan bajo una fuente propia
identificada como **Simulado**, y por tanto siempre es posible distinguirlas de
las efectivas.

```bash
python backend/scripts/generar_periodos.py             # completar hasta el mes actual
python backend/scripts/generar_periodos.py --simular   # revisar sin escribir
python backend/scripts/generar_periodos.py --limpiar   # conservar solo las efectivas
```

---

## Arquitectura

Arquitectura en cuatro capas, según lo definido en el diseño del sistema:

```
┌─────────────────────────────────────────────────────┐
│  Presentación    frontend/   HTML · CSS · JavaScript │
│                              Chart.js                │
├─────────────────────────────────────────────────────┤
│  Aplicación      backend/app/api.py    Flask (REST)  │
│                  backend/app/auth.py   Autenticación │
├─────────────────────────────────────────────────────┤
│  Procesamiento   backend/app/etl.py    ETL           │
│                  backend/app/kpi.py    Cálculo KPI   │
├─────────────────────────────────────────────────────┤
│  Almacenamiento  PostgreSQL (Supabase)               │
└─────────────────────────────────────────────────────┘
```

La comunicación entre capas sigue el patrón cliente-servidor: el navegador
consume una API REST que devuelve JSON.

---

## Estructura del proyecto

```
Proyecto_KPI/
├── .env.ejemplo                  Plantilla de configuración
├── Procfile                      Arranque en el servidor
├── railway.json                  Configuración de despliegue
├── requirements.txt
├── pytest.ini
│
├── backend/
│   ├── run.py                    Punto de entrada del servidor
│   ├── requirements.txt
│   │
│   ├── app/                      Aplicación
│   │   ├── config.py             Configuración y variables de entorno
│   │   ├── db.py                 Acceso a la base de datos
│   │   ├── auth.py               Autenticación y control de acceso (RF4)
│   │   ├── etl.py                Extracción, transformación y carga (RF1-RF3)
│   │   ├── kpi.py                Evaluación y proyecciones (RF10)
│   │   ├── notificaciones.py     Alertas de desempeño (RF7)
│   │   ├── reportes.py           Reportes consolidados (RF6)
│   │   ├── conectores.py         Extracción desde fuentes externas
│   │   └── api.py                Endpoints REST
│   │
│   ├── database/
│   │   └── migrations/           Esquema versionado
│   │       ├── 01_esquema.sql            Modelo lógico (Tablas 17-23)
│   │       ├── 02_datos_iniciales.sql    Roles, usuarios, procesos y KPI
│   │       ├── 03_seguridad_rls.sql      Row Level Security (RNF3)
│   │       ├── 04_ampliacion_catalogo.sql
│   │       ├── 05_notificaciones.sql
│   │       ├── 06_incidencias.sql
│   │       └── 07_trazabilidad_cargas.sql
│   │
│   └── scripts/                  Utilidades de operación
│       ├── init_db.py            Creación del esquema y verificación
│       ├── importar_excel.py     Importación del catálogo institucional
│       ├── medir_rendimiento.py  Medición de tiempos (RNF1)
│       ├── generar_periodos.py   Mediciones para demostración
│       ├── alinear_catalogo.py   Ajuste a las fichas técnicas
│       └── servidor_correo_prueba.py
│
├── frontend/                     Capa de presentación
│   ├── login.html
│   ├── dashboard.html
│   ├── assets/
│   ├── css/
│   └── js/
│
├── .github/workflows/            Integración continua
│
├── tests/                        Pruebas automatizadas
│   ├── test_kpi.py               Evaluación y proyecciones
│   ├── test_etl.py               Fórmulas y validaciones
│   ├── test_seguridad.py         Cifrado, sesiones y permisos
│   ├── test_api.py               Endpoints y contratos
│   └── test_e2e.py               Integración y flujos completos
│
└── docs/
    ├── despliegue.md             Publicación en Railway
    ├── plan_pruebas.md           Plan de aseguramiento de la calidad
    ├── manual_uso.md             Manual de usuario
    ├── resumen_reunion.md        Resumen para reunión de avance
    ├── guia_defensa.md           Guion y preguntas previsibles
    ├── argumentos_defensa.md     Hallazgos e impacto del trabajo
    ├── evidencia/                Salidas de respaldo
    ├── correcciones_documento.md Revisión de la memoria frente al sistema
    ├── memoria/                  Figuras, capturas y herramientas de la memoria
    ├── plantillas/               Archivos CSV de ejemplo
    └── fuentes/                  Documentos institucionales (no versionados)
```

---

## Instalación y puesta en marcha

### 1. Instalar dependencias

```bash
pip install -r backend/requirements.txt
```

### 2. Crear la base de datos

```bash
python backend/scripts/init_db.py
```

El script crea las siete tablas del modelo lógico y carga los datos iniciales
(roles, usuarios, los cuatro procesos críticos y las fichas técnicas de los
once KPI).

Requiere la variable `SUPABASE_DB_PASSWORD` en el archivo `.env`. Si no está
presente, el script genera `backend/database/migrations/instalar_completo.sql` para ejecutarlo
manualmente desde el SQL Editor de Supabase.

Para comprobar el estado de la base en cualquier momento:

```bash
python backend/scripts/init_db.py --verificar
```

### 3. Importar el catálogo institucional

```bash
python backend/scripts/importar_excel.py "<ruta>/KPIs_TI_Procesos_v2.xlsx"
```

Carga los 21 procesos, los 44 indicadores con sus fichas técnicas y los 44
resultados históricos medidos entre septiembre de 2024 y marzo de 2025.
Reemplaza el catálogo existente, sin afectar a los usuarios ni a los roles.

Para revisar lo que se importaría sin escribir en la base:

```bash
python backend/scripts/importar_excel.py "<ruta>/KPIs_TI_Procesos_v2.xlsx" --simular
```

Este paso es opcional: sin él, el sistema opera con el catálogo base de los
cuatro procesos críticos definido en `02_datos_iniciales.sql`.

### 4. Levantar el servidor

```bash
python backend/run.py
```

Abrir <http://127.0.0.1:5000> en el navegador.

---

## Usuarios de prueba

| Correo | Rol | Permisos |
|---|---|---|
| `gerente@horizonte.cl` | Gerente | Vista ejecutiva consolidada |
| `lider@horizonte.cl` | Líder | Dashboards de cumplimiento y tendencias |
| `analista@horizonte.cl` | Analista | Carga de archivos y validación de datos |
| `admin@horizonte.cl` | Administrador | Administración y carga de datos |

Contraseña para todos los perfiles: `1234`

Las contraseñas se almacenan cifradas con PBKDF2-SHA256 (RNF3); el valor en
texto plano solo existe en este entorno de prueba.

---

## Carga de datos

Los perfiles **Analista** y **Administrador** disponen de la sección *Carga de
datos*. El sistema valida el archivo, aplica las fórmulas y registra los
resultados.

En `docs/plantillas/` hay un archivo por proceso con seis períodos de
datos, que sirven tanto de prueba como de plantilla.

> **Precaución.** Las plantillas usan los períodos 2025-01 a 2025-06, que se
> superponen con las mediciones efectivas del levantamiento (hasta 2025-03).
> Como recargar un período lo actualiza, cargarlas en la base real reemplaza
> esas mediciones. Para probar la carga, use una base de prueba o cambie los
> períodos del archivo.

### Formato de los archivos

Todos los archivos son CSV separados por coma, codificados en UTF-8, con una
columna `periodo` en formato `AAAA-MM`.

**cambios.csv**
```
periodo,cambios_solicitados,cambios_aceptados,cambios_urgentes,cambios_implementados,cambios_revertidos,cambios_error_certificacion
```

**incidentes.csv**
```
periodo,incidentes_creados,incidentes_cerrados,horas_totales_resolucion
```

**requerimientos.csv**
```
periodo,requerimientos_cerrados,requerimientos_rechazados,dias_totales_resolucion,requerimientos_dentro_sla
```

**demanda.csv**
```
periodo,solicitudes_totales,dias_totales_evaluacion,solicitudes_dentro_sla
```

Volver a cargar un período ya registrado actualiza el resultado en lugar de
duplicarlo.

### Trazabilidad de las cargas

Cada carga genera metadatos asociados: el usuario responsable, la fecha, el
archivo de procedencia, el proceso, las filas procesadas, los períodos cargados
y la cantidad de advertencias. El historial se consulta en `/api/cargas`.

Antes del cálculo, el sistema ordena la serie cronológicamente y detecta
valores atípicos mediante la desviación absoluta respecto a la mediana. Los
valores atípicos se informan como advertencia pero se registran igualmente,
ya que pueden corresponder a situaciones operativas reales.

---

## Endpoints de la API

| Método | Ruta | Descripción |
|---|---|---|
| `GET` | `/api/salud` | Estado de la conexión con la base de datos |
| `POST` | `/api/login` | Autenticación; devuelve el token de sesión |
| `GET` | `/api/sesion` | Datos del usuario autenticado |
| `GET` | `/api/procesos` | Procesos de TI registrados |
| `GET` | `/api/kpis?proceso=` | Indicadores con valor, estado, histórico y proyección |
| `GET` | `/api/resumen` | Cumplimiento promedio por proceso |
| `GET` | `/api/alertas` | Indicadores fuera de meta |
| `POST` | `/api/notificar` | Emite una alerta al responsable del proceso |
| `GET` | `/api/notificaciones` | Historial de notificaciones emitidas |
| `POST` | `/api/carga` | Carga de archivo CSV y ejecución del ETL |
| `GET` | `/api/exportar?proceso=` | Exportación de resultados en CSV |
| `GET` | `/api/reporte?proceso=` | Reporte consolidado imprimible (PDF) |
| `POST` | `/api/incidencias` | Registro de una incidencia técnica |
| `GET` | `/api/incidencias` | Incidencias reportadas |
| `GET` | `/api/cargas` | Historial de cargas con su trazabilidad |
| `GET` | `/api/conectores` | Estado de las fuentes externas |
| `POST` | `/api/sincronizar` | Extracción directa desde Jira |

Salvo `/api/salud` y `/api/login`, todos los endpoints requieren un token válido
en la cabecera `Authorization: Bearer <token>`.

---

## Trazabilidad con los requisitos

| Requisito | Implementación |
|---|---|
| RF1 Carga de archivos | `etl.py` · admite CSV y Excel (.xlsx) |
| RF2 Validación automática | `etl.validar_y_leer()` · normalización con pandas/NumPy |
| RF3 Procesamiento de indicadores | `etl.CALCULADORAS` |
| RF4 Usuarios y autenticación | `auth.py` · tablas `rol` y `usuario` |
| RF5 Dashboards personalizados | Seis vistas de análisis, con enfoque según el perfil |
| RF6 Exportación de resultados | `/api/exportar` (CSV) · `/api/reporte` (PDF) |
| RF7 Alertas automáticas | `kpi.alertas()` · panel de alertas · `notificaciones.py` |
| RF9 Seguimiento histórico | Tabla `resultado_kpi` por período |
| RF10 Módulo predictivo básico | `kpi.proyectar()` (regresión lineal) |
| RF8 Registro de incidencias | `/api/incidencias` · tabla `incidencia` |
| RNF1 Rendimiento | `medir_rendimiento.py` · máximo medido 1,743 s |
| RNF3 Seguridad | PBKDF2-SHA256 · roles · Row Level Security |
| RNF4 Escalabilidad | Nuevos KPI se agregan como registros, sin tocar el esquema |
| RNF5 Usabilidad | Interfaz responsiva; en pantallas angostas el encabezado se superpone a las pestañas (pendiente) |

---

## Vistas según el perfil (RF5)

El panel se adapta al perfil del usuario, conforme a los usuarios definidos en
el alcance del proyecto:

| Perfil | Vista | Nivel | Carga | Notifica | Reportes |
|---|---|---|---|---|---|
| Gerente | Vista ejecutiva | Estratégico | — | Sí | Sí |
| Líder | Dashboard consolidado | Táctico | — | Sí | Sí |
| Analista | Panel de análisis | Táctico | Sí | — | Sí |
| Administrador | Panel de administración | Estratégico | Sí | Sí | Sí |

Todos los perfiles parten mostrando los cuatro procesos críticos que conforman
el alcance del proyecto y conservan acceso al resto del catálogo desde el
selector de procesos.

---

## Pruebas automatizadas

```bash
python -m pytest
```

**201 pruebas** organizadas por tipo:

| Módulo | Pruebas | Qué verifica |
|---|---:|---|
| `test_etl.py` | 37 | Fórmulas, validaciones de integridad y normalización |
| `test_kpi.py` | 53 | Evaluación del desempeño, cumplimiento y proyecciones |
| `test_seguridad.py` | 21 | Cifrado, sesiones y atribuciones por perfil |
| `test_api.py` | 49 | Endpoints, contratos y códigos de respuesta |
| `test_e2e.py` | 41 | Integración, flujos completos, rendimiento y concurrencia |

Las tres primeras baterías se ejecutan sin base de datos ni servidor. Las de
extremo a extremo requieren el servidor en ejecución y se omiten solas si no
responde.

El plan completo está en [docs/plan_pruebas.md](docs/plan_pruebas.md).

---

## Medición de rendimiento (RNF1)

```bash
python backend/scripts/medir_rendimiento.py
```

Mide los tiempos de respuesta de cada operación y los contrasta con el umbral
de 10 segundos establecido en el requisito. Resultados registrados en
[docs/evidencia/medicion_rendimiento.txt](docs/evidencia/medicion_rendimiento.txt),
sobre 3 repeticiones (son las cifras de la Tabla 25 de la memoria):

| Operación | Promedio | Máximo |
|---|---|---|
| Autenticación | 0,568 s | 0,590 s |
| Consulta de KPI (críticos) | 0,785 s | 0,844 s |
| Consulta de KPI (catálogo completo) | 0,811 s | 0,880 s |
| Resumen por proceso | 0,980 s | 1,217 s |
| Consulta de alertas | 0,867 s | 0,947 s |
| Carga y procesamiento ETL | 1,006 s | 1,264 s |
| Exportación CSV | 1,091 s | 1,394 s |
| Generación de reporte | 1,636 s | 1,743 s |

Todas las operaciones se completan bajo el umbral. Los tiempos incluyen la
latencia de red hacia la base de datos alojada en la nube.

---

## Módulo de alertas y notificaciones (RF7)

El sistema evalúa el estado de cada indicador y, cuando se clasifica como
*En riesgo* o *Bajo desempeño*, habilita un control de alerta (🚨) junto al
indicador, tanto en el panel superior como en la tabla de detalle.

Al accionarlo se despliega una ventana modal que identifica el indicador, su
proceso, el valor registrado, la meta comprometida y el destinatario, y solicita
confirmación antes de emitir la notificación. Una vez confirmada, se muestra el
mensaje generado y la notificación queda registrada en la tabla `notificacion`.

El destinatario corresponde al **dueño del proceso** definido en el catálogo,
de modo que la alerta llega a quien tiene responsabilidad sobre el indicador.

La emisión está restringida a los perfiles **Gerente**, **Líder** y
**Administrador**; el Analista visualiza las alertas pero no puede emitirlas.
El sistema tampoco permite notificar un indicador que cumple su meta.

### Envío por correo

En esta etapa el envío es **simulado**: la notificación se registra y se
confirma en pantalla, dejando trazabilidad de quién notificó, a quién y en qué
estado se encontraba el indicador.

La integración con un servidor SMTP está contemplada en el diseño y se
concentra en la función `_enviar_por_correo` de
[notificaciones.py](backend/app/notificaciones.py). Al implementarla, el canal
cambia de `Simulado` a `Correo` sin modificar el resto del flujo ni el modelo
de datos.

---

## Seguridad de la base de datos

El acceso a la base de datos está restringido en tres niveles, en cumplimiento
del requisito no funcional RNF3:

**1. Row Level Security (RLS)**
Las siete tablas tienen RLS habilitado y forzado, sin políticas de acceso
público definidas. En PostgreSQL, una tabla con RLS activo y sin políticas
deniega toda consulta a los roles `anon` y `authenticated`.

**2. Revocación de privilegios**
Como barrera adicional e independiente de RLS, se revocan todos los privilegios
sobre tablas, secuencias y funciones para esos roles, incluyendo los privilegios
por defecto de objetos futuros.

**3. Acceso exclusivo desde la capa de aplicación**
El navegador nunca consulta la base de datos directamente: toda petición pasa
por la API REST en Flask, que se conecta con la clave de servicio. Esa clave no
está sujeta a RLS, por lo que el backend opera con normalidad mientras el
acceso anónimo permanece cerrado.

El control de acceso por perfil (Gerente, Líder, Analista, Administrador) se
resuelve en `backend/app/auth.py`, mediante tokens firmados y decoradores de
autorización sobre cada endpoint.

Para auditar el estado de la protección:

```bash
python backend/scripts/init_db.py --verificar
```

El comando intenta leer cada tabla con la clave pública e informa si alguna
resultara accesible.

> **Nota sobre las claves.** La clave secreta (`SUPABASE_SECRET_KEY`) es de uso
> exclusivo del servidor y nunca se expone al navegador; el archivo `.env` está
> excluido del control de versiones.

---

## Alcances y limitaciones

Conforme a lo declarado en la memoria, el sistema es un **prototipo funcional**:

- La carga de datos es mediante archivos CSV o Excel; el conector con Jira está
  desarrollado, pero requiere credenciales institucionales para operar.
- La actualización de los indicadores no es en tiempo real: depende de la
  periodicidad con que se carguen los archivos.
- El módulo predictivo se limita a proyecciones estadísticas lineales sobre la
  serie histórica; no incorpora algoritmos de Machine Learning.
- El alcance cubre los cuatro procesos críticos definidos en el diagnóstico.
- Las mediciones combinan registros efectivos del levantamiento (anonimizados
  bajo la identidad AFP Horizonte) y mediciones simuladas, identificadas con la
  fuente *Simulado*. Cinco de los once indicadores del alcance son íntegramente
  simulados.
- En el plan gratuito, Supabase suspende el proyecto tras un período de
  inactividad: antes de una demostración hay que reactivarlo desde su panel.

---

## Nota sobre el motor de base de datos

El diseño original contempla **Oracle Database Express Edition (XE)**. Esta
implementación utiliza **PostgreSQL sobre Supabase**, manteniendo íntegro el
modelo lógico: las siete tablas, sus claves primarias y foráneas, las
restricciones de integridad y la normalización hasta 3FN.

El cambio responde a que Supabase permite operar el prototipo sin instalación
local del motor, facilitando su despliegue y evaluación. La capa de acceso a
datos está encapsulada en `backend/app/db.py`, de modo que una eventual
migración a Oracle XE solo afecta a ese módulo.
