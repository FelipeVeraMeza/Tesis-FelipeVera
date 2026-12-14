# Aplica las correcciones de la comisión (SK, RC, JG) al informe de avance 66 %.
# Uso: python build.py <document.xml entrada> <document.xml salida> <params.json>
import sys, json, re
from lxml import etree
sys.path.insert(0, __import__('os').path.dirname(__file__))
from lib_docx import *

src, dst, prm = sys.argv[1], sys.argv[2], sys.argv[3]
P = json.load(open(prm, encoding='utf8'))
tree = etree.parse(src)
body = tree.getroot().find(q('body'))
E = list(body)  # referencias por índice original


def chk(i, start):
    t = txt(E[i]).strip()
    assert t.startswith(start), f'[{i}] esperaba "{start}" y hay "{t[:60]}"'
    return E[i]


def ph(key, label):
    v = P.get(key)
    return str(v) if v not in (None, '') else f'<hl>[completar: {label}]</hl>'


def fmt_clp(n):
    return f'{round(n):,}'.replace(',', '.')


def fmt_dec(x, d=1):
    return f'{x:.{d}f}'.replace('.', ',')


# ---------- datos derivados ----------
VH = 10000           # valor hora supuesto (CLP)
TC = 950             # tipo de cambio supuesto (CLP/USD)
USU = 10             # usuarios supuestos
DEV = 560 * VH
PBI_IMPL = 280 * VH
LIC = USU * 14 * 12 * TC
MANT = 4 * 12 * VH
TCO_PROP = DEV + 3 * MANT
TCO_PBI = PBI_IMPL + 3 * (LIC + MANT)
# Línea base estimada por el autor (docs/argumentos_defensa.md): minutos por indicador y minutos de carga
N_KPI = 11
MIN_KPI = P.get('minutos_por_indicador') or 25
M = P.get('minutos_sistema') or 8
META = P.get('meta_reduccion') or 80
MAN_MIN = N_KPI * MIN_KPI
H = MAN_MIN / 60
H_TXT = fmt_dec(H)
RED = (1 - M / MAN_MIN) * 100
MARGEN = round(MAN_MIN * (1 - META / 100) - M)      # minutos disponibles para preparar los archivos sin perder la meta
AHORRO = (MAN_MIN - M) / 60 * 12 * VH
AH_PROP = AHORRO - MANT
AH_PBI = AHORRO - MANT - LIC
H_REC3 = (DEV / 3 + MANT) / 12 / VH                 # horas mensuales evitadas para recuperar la inversión en 3 años
PBI_MIN_HH = (TCO_PROP - 3 * (LIC + MANT)) / VH     # HH de implementación de Power BI que igualan el costo a 3 años
EXP = bool(P.get('puntajes'))                       # False: objetivo 7 declarado parcial

HL = '<hl>'
# =====================================================================
# Plantillas
T_BODY = chk(148, 'Las Gerencias de Tecnologías')
T_BOLDHEAD = chk(216, 'Arquitectura general del sistema')
T_BULLET = chk(240, 'Limpieza y normalización')
T_NOTE = chk(1238, 'Nota.')
T_TLABEL = chk(498, 'Tabla 6')
T_TTITLE = chk(499, 'Evaluación de la factibilidad económica')
T_TBL = E[500]
T_H2 = chk(1271, 'CONCLUSIONES')
T_H3 = chk(195, 'Objetivo General')
T_PAGEBREAK = E[1362]
T_LIMIT = chk(475, 'Disponibilidad de mediciones')
T_OBJ = chk(198, 'Identificar y sistematizar')
TPL_TBL = clean_clone(T_TBL)


def body_p(m):
    return new_par(T_BODY, m)


def head_p(m):
    return new_par(T_BOLDHEAD, m)


def bullet_p(m):
    return new_par(T_BULLET, m, bold=False)


def note_p(m):
    return new_par(T_NOTE, '<i>Nota.</i> ' + m, bold=False, italic=False)


def tlabel_p(m):
    return new_par(T_TLABEL, m)


def ttitle_p(m):
    return new_par(T_TTITLE, m)


# =====================================================================
# RESUMEN
set_par(chk(60, 'La Gerencia de Tecnologías'),
        'La Gerencia de Tecnologías de la Información de una administradora de fondos de pensiones, referida como AFP Horizonte, elabora '
        'sus indicadores de desempeño de forma manual a partir de planillas descargadas desde distintas plataformas, tarea que demanda un '
        f'tiempo estimado de {H_TXT} horas mensuales, expone la información a errores y no deja trazabilidad. Este trabajo diseñó e '
        'implementó un modelo de seguimiento del desempeño basado en inteligencia de negocios para cuatro procesos críticos: gestión de '
        'cambios, de incidentes, de requerimientos y de la demanda. A partir de una adaptación del ciclo de vida de Kimball, se modelaron '
        'los procesos con BPMN, se definieron once indicadores clave de desempeño (KPI) y se construyó un sistema web en cuatro capas con '
        'Python, Flask y PostgreSQL. El sistema valida los archivos de datos, calcula los indicadores, evalúa su cumplimiento, proyecta su '
        'tendencia y notifica las desviaciones, con vistas para cuatro perfiles de usuario. Las 201 pruebas automatizadas resultaron '
        'aprobadas, los diez requisitos funcionales quedaron implementados y todas las operaciones respondieron en menos de dos segundos. '
        f'Se estima que la elaboración del reporte mensual se reduce de {H_TXT} horas a unos {M} minutos de carga. '
        + (f'El juicio de {ph("n_expertos", "n.º")} expertos otorgó al sistema un promedio de {ph("promedio_expertos", "promedio")} sobre 5. '
           if EXP else '') +
        'Como limitaciones, esta reducción no se midió en la operación real, cinco indicadores se evaluaron con mediciones simuladas, '
        + ('' if EXP else 'el juicio de expertos quedó diseñado, pero no aplicado, ') +
        'y la disponibilidad y la confiabilidad del sistema no se verificaron.')
set_par(chk(61, 'Palabras clave'), '<i>Palabras clave:</i> inteligencia de negocios, indicadores clave de desempeño, gestión de servicios '
        'de TI, ETL, dashboard', bold=False)

# =====================================================================
# INTRODUCCIÓN
set_par(chk(128, 'Ante esta situación'),
        'Ante esta situación, se propone un modelo de seguimiento del desempeño basado en inteligencia de negocios, materializado en un '
        'sistema que centraliza, procesa y visualiza los indicadores clave de desempeño de los procesos de TI, de modo que cada nivel de '
        'decisión disponga de una lectura oportuna de los resultados y de las desviaciones que requieren acción. El proyecto se centra en '
        'cuatro procesos críticos de la Gerencia de TI: gestión de incidentes, gestión de cambios, gestión de requerimientos y gestión '
        'de la demanda, seleccionados por su relevancia operativa y su influencia directa en la satisfacción de los usuarios. El aporte '
        'del trabajo no se limita a la automatización de tareas: el modelo define cómo un catálogo de indicadores institucionales se '
        'convierte en un ciclo de control repetible, que puede extenderse a otros procesos de la Gerencia.')
set_par(chk(130, 'Finalmente, el presente documento'),
        'El documento se estructura de la siguiente manera: en primer lugar se presentan el planteamiento del problema, con la línea '
        'base del proceso manual, y los objetivos del proyecto; luego se describen la solución propuesta, la metodología, el '
        'cronograma, los alcances y las factibilidades, y el marco teórico y el estado del arte que sustentan la propuesta. El '
        'desarrollo técnico se expone en las secciones de diagnóstico, definición de indicadores, requisitos, arquitectura e '
        'implementación, seguidas de las pruebas, la validación y las conclusiones. Los anexos contienen el instrumento '
        'de validación, el formato de los archivos de carga, los servicios de la API y la evidencia de las mediciones de rendimiento. '
        'Se espera mostrar que el modelo puede reducir el tiempo de elaboración de los reportes de indicadores frente al proceso manual.')

# =====================================================================
# PLANTEAMIENTO: línea base
p164 = chk(164, 'Actualmente, la generación de indicadores')
insert_after(p164, body_p(
    'Para dimensionar el problema se construyó una línea base del procedimiento manual. Como no se dispuso de registros del tiempo que '
    'la Gerencia dedica a esta tarea, se trata de una estimación del autor con supuestos explícitos: cada indicador requiere en promedio '
    f'{MIN_KPI} minutos para descargar los datos, depurarlos, aplicar la fórmula y elaborar el gráfico. Con los once indicadores del '
    f'alcance, cada ciclo mensual demanda {MAN_MIN} minutos, es decir, cerca de {H_TXT} horas mensuales y {round(H * 12)} horas anuales, '
    'distribuidas en al menos cuatro planillas, una por proceso. La fuente primaria de las mediciones registradas en el levantamiento '
    'institucional es la herramienta Jira. Además, como el informe es mensual, un hecho ocurrido al inicio del '
    'período puede tardar hasta 30 días en reflejarse en los indicadores.'),
    body_p(
    'Tampoco se dispuso de un registro de errores o reprocesos, por lo que el riesgo se dimensiona con evidencia externa. Panko (2000) '
    'reúne siete auditorías de planillas de cálculo utilizadas en organizaciones, que detectaron errores en el 24 % de las 367 planillas '
    'revisadas; en las auditorías más recientes, con mejores métodos de detección, la proporción fue de al menos un 86 %. Estas cifras no '
    'describen a AFP Horizonte, pero muestran que la consolidación manual en planillas es una fuente frecuente de errores.'))
set_par(chk(167, 'En coherencia con lo anterior'),
        'En coherencia con lo anterior, la pregunta de investigación que orienta este estudio es la siguiente: ¿Cómo puede un modelo de '
        'seguimiento del desempeño basado en inteligencia de negocios, materializado en un sistema de visualización de KPI, contribuir a '
        'mejorar la eficiencia en la elaboración de los reportes de indicadores y la gestión del desempeño en una Gerencia de '
        'Tecnologías de la Información?')

# =====================================================================
# OBJETIVOS (SMART)
set_par(chk(196, 'Desarrollar un sistema semiautomatizado'),
        'Diseñar e implementar un modelo de seguimiento del desempeño basado en inteligencia de negocios para los cuatro procesos '
        'críticos de la Gerencia de TI de AFP Horizonte (cambios, incidentes, requerimientos y demanda), materializado en un sistema '
        'web que calcule, evalúe y visualice sus once indicadores clave de desempeño (KPI), con el fin de reducir en al menos un '
        f'{META} % el tiempo estimado de elaboración del reporte mensual de indicadores respecto del proceso manual, al cierre de '
        'Proyecto de Título II (diciembre de 2026).')
OBJ = [
    ('Identificar y sistematizar los indicadores clave de desempeño (KPI) de los cuatro procesos críticos de la Gerencia de TI.',
     'once fichas técnicas completas, con fórmula, meta, tendencia y periodicidad (Tablas 11 a 14).'),
    ('Modelar los procesos críticos y los flujos de información que originan los datos de cada indicador.',
     'cuatro diagramas BPMN con sus tablas de actividades y puntos de control (Figuras 9 a 12 y Tablas 7 a 10).'),
    ('Especificar los requisitos funcionales y no funcionales del sistema conforme a la norma ISO/IEC 25010.',
     'requisitos documentados y trazables hasta su implementación (Tablas 15, 16, 26 y 27).'),
    ('Diseñar la arquitectura del sistema y su modelo de datos relacional.',
     'vistas C4, arquitectura por capas y modelo de datos normalizado hasta la 3FN (Figuras 1 a 3, 13, 25 y 26).'),
    ('Desarrollar los procesos de carga, validación, cálculo y almacenamiento de datos (ETL).',
     'cálculo automático de los once KPI en menos de 10 segundos por archivo cargado (RNF1).'),
    ('Implementar dashboards diferenciados por perfil para la visualización, alerta y proyección de los KPI.',
     'diez requisitos funcionales implementados y verificados mediante pruebas automatizadas (Tabla 26).'),
    ('Validar el modelo y el sistema mediante juicio de expertos y pruebas basadas en escenarios.',
     'pruebas automatizadas aprobadas y promedio igual o superior a 4,0 de 5 en cada criterio del instrumento, aplicado a al menos tres '
     'expertos (Anexo A' + (' y Tabla 28).' if EXP else ').')),
]
for k, (o, ind) in enumerate(OBJ):
    starts = ['Identificar', 'Modelar', 'Especificar', 'Diseñar', 'Desarrollar', 'Implementar', 'Validar'][k]
    set_par(chk(198 + k, starts), f'{o} <i>Indicador de logro:</i> {ind}')
insert_after(E[204], body_p(
    'Los objetivos específicos 1 a 4 corresponden a Proyecto de Título I y los objetivos 5 a 7 a Proyecto de Título II, según los '
    'plazos del cronograma (Tablas 3 y 4).'))
# Tabla 2
t2 = E[207]
assert txt(t2).startswith('Objetivos específicos')
for k, tr in enumerate(rows(t2)[1:]):
    cs = cells(tr)
    set_cell(cs[0], OBJ[k][0])
    prev = txt(cs[2]).strip()
    prev = prev if prev.endswith('.') else prev + '.'
    set_cell(cs[2], f'{prev} <i>Indicador de logro:</i> {OBJ[k][1]}')

for t in t2.iter(q('t')):
    if t.text and 'Validación con usuarios tipo y ajustes visuales' in t.text:
        t.text = t.text.replace('Validación con usuarios tipo y ajustes visuales', 'Revisión de usabilidad y ajustes visuales')

# =====================================================================
# SOLUCIÓN PROPUESTA: el modelo como aporte central
set_par(chk(212, 'Este proyecto plantea'),
        'Este proyecto plantea un modelo de seguimiento del desempeño de los procesos de Tecnologías de la Información (TI), '
        'materializado en un sistema web y aplicado al caso de una Administradora de Fondos de Pensiones (AFP), denominada '
        'ficticiamente AFP Horizonte por motivos de confidencialidad.')
p213 = chk(213, 'El objetivo de la propuesta es')
viejo = 'es automatizar el control, análisis y visualización de los indicadores clave de desempeño (KPI) de los procesos críticos de la Gerencia de TI'
assert viejo in txt(p213), txt(p213)
set_par(p213, txt(p213).replace(viejo, 'es que la Gerencia de TI disponga de un ciclo repetible de control, análisis y visualización de los '
                                'indicadores clave de desempeño (KPI) de sus procesos críticos'))
insert_after(chk(214, 'El sistema propuesto busca'),
    head_p('Modelo de seguimiento del desempeño propuesto'),
    body_p('El aporte central del trabajo es un modelo de seguimiento del desempeño para gerencias de TI, basado en los principios de la '
           'inteligencia de negocios y en la mejora continua que promueven los marcos de gestión de servicios (Axelos, 2019; ISO/IEC, 2018). '
           'El modelo define cómo un catálogo de indicadores institucionales se transforma en un ciclo de control repetible, compuesto por '
           'cinco componentes que se encadenan y retroalimentan:'),
    bullet_p('<b>Definición del desempeño:</b> cada proceso se modela en BPMN y cada indicador se formaliza en una ficha técnica con '
             'fórmula, meta, tendencia esperada, periodicidad y responsable.'),
    bullet_p('<b>Captura y gobierno del dato:</b> las mediciones ingresan mediante archivos con un formato único por proceso, que se '
             'validan antes de almacenarse y dejan registro de su origen.'),
    bullet_p('<b>Cálculo y evaluación:</b> las fórmulas de las fichas se aplican de forma automática y cada resultado se clasifica frente '
             'a su meta (cumple, en riesgo o bajo desempeño), con una proyección del período siguiente.'),
    bullet_p('<b>Visualización por nivel de decisión:</b> la información se presenta en vistas estratégicas para la gerencia y tácticas '
             'para líderes y analistas de proceso.'),
    bullet_p('<b>Acción y retroalimentación:</b> las desviaciones generan alertas dirigidas al responsable del proceso y reportes '
             'consolidados, cuyo seguimiento cierra el ciclo de mejora continua.'),
    body_p('El sistema desarrollado es la materialización de este modelo, por lo que su arquitectura responde a la operación del ciclo '
           'completo de control y no solo a la automatización de tareas. La definición del desempeño se materializa en el catálogo de '
           'indicadores y metas de la base de datos; la captura, en el módulo de gestión de datos; el cálculo y la evaluación, en el '
           'módulo de procesamiento; la visualización por nivel de decisión, en el módulo de visualización y en el control de acceso por '
           'perfil; y la acción y retroalimentación, en el módulo de alertas, reportes y predicción. El modelo es, además, independiente '
           'de los cuatro procesos del caso: incorporar otro proceso requiere modelarlo, definir sus fichas y su formato de carga, sin '
           'modificar la estructura del sistema, lo que se verificó al ampliar el catálogo de 11 a 44 indicadores (Tabla 27).'))
set_par(chk(217, 'El modelo propuesto se estructura'),
        'El sistema que materializa el modelo se estructura en cinco módulos principales, que representan el flujo funcional y los '
        'componentes de interacción. Esta arquitectura centraliza la información, automatiza los cálculos de indicadores y facilita su '
        'análisis visual mediante un entorno web de fácil acceso para los distintos roles de la Gerencia de Tecnologías de la '
        'Información (TI):')

# =====================================================================
# METODOLOGÍA
set_par(chk(354, 'La presente investigación'),
        'La presente investigación se enmarca en un enfoque aplicado, con un diseño descriptivo y no experimental. El estudio se orienta '
        'al diseño y la implementación de un modelo de seguimiento del desempeño de los procesos de Tecnologías de la '
        'Información (TI), materializado en un sistema web, tomando como caso de estudio la Gerencia de TI de una '
        'Administradora de Fondos de Pensiones, referida en este documento como AFP Horizonte. El propósito central es proponer un '
        'modelo funcional capaz de integrar, procesar y visualizar los Indicadores Clave de Desempeño (KPI) de los procesos críticos, '
        'asegurando la trazabilidad y la confiabilidad de los datos sin intervenir directamente en el entorno productivo real de la '
        'organización.')
set_par(chk(355, 'Para la ejecución del proyecto'),
        'Para la ejecución del proyecto se adoptó una metodología incremental y modular, basada en una adaptación del ciclo de vida de '
        'inteligencia de negocios propuesto por Kimball y Ross (2013). Este ciclo fue concebido para proyectos de almacenes de datos '
        '(<i>data warehouse</i>) con modelos dimensionales; en esta investigación se conservan sus fases y su secuencia, pero el modelo '
        'dimensional se sustituye por un modelo relacional normalizado hasta la tercera forma normal (3FN), adecuado al volumen acotado '
        'del caso, decisión que se discute en el marco teórico. Esta adaptación permite ajustar el desarrollo a un entorno técnico '
        'compuesto por Python para el procesamiento, PostgreSQL para el almacenamiento y tecnologías web (HTML, CSS y JavaScript) para '
        'la visualización en dashboards.')
insert_after(chk(371, 'La etapa final consiste'),
    body_p('La correspondencia entre las fases del ciclo de vida de Kimball y Ross (2013), su aplicación en este trabajo y los '
           'artefactos generados es la siguiente:'),
    bullet_p('<b>Planificación y definición de requerimientos:</b> diagnóstico de los procesos en BPMN (Figuras 9 a 12 y Tablas 7 a 10), '
             'fichas técnicas de los KPI (Tablas 11 a 14) y requisitos del sistema (Tablas 15 y 16).'),
    bullet_p('<b>Diseño técnico de la arquitectura:</b> vistas C4 (Figuras 1 a 3) y arquitectura por capas (Figura 13).'),
    bullet_p('<b>Modelado de datos:</b> modelo entidad–relación (Figura 25), modelo lógico (Tablas 17 a 23) y modelo físico (Figura 26), '
             'en reemplazo del modelo dimensional.'),
    bullet_p('<b>Diseño y desarrollo del ETL:</b> módulo de carga y validación (Figura 32) y formato de los archivos de carga (Anexo B).'),
    bullet_p('<b>Desarrollo de la aplicación de inteligencia de negocios:</b> interfaz por perfiles (Figuras 35 a 45) y servicios de la '
             'API REST (Anexo C).'),
    bullet_p('<b>Despliegue y validación:</b> pruebas automatizadas, rendimiento y trazabilidad (Tablas 24 a 27) y juicio de expertos '
             + ('(Anexo A y Tabla 28).' if EXP else '(Anexo A).')),
    bullet_p('<b>Mantenimiento y crecimiento:</b> líneas de evolución planteadas como trabajos futuros.'))

# =====================================================================
# CRONOGRAMA (duraciones coherentes con las fechas, en días corridos)
set_par(chk(399, 'Actividades y duración de proyecto de título 1'), 'Actividades y duración de Proyecto de Título I')
t3 = E[400]
r3 = rows(t3)
assert '25 días' in txt(r3[1]) and '30 días' in txt(r3[7]), 'Tabla 3 inesperada'
set_cell(cells(r3[1])[2], '18 días')
set_cell(cells(r3[7])[2], '9 días')
set_cell(cells(r3[2])[4], '6 de junio')     # fecha de la carta Gantt (Figura 5); 16 de mayo a 6 de junio = 22 días
set_cell(cells(r3[7])[1], 'Diseño preliminar del prototipo de dashboards y validación preliminar.')
p391 = chk(391, 'La segunda etapa abordó')
assert 'se ejecutaron las pruebas de validación con los usuarios clave' in txt(p391)
set_par(p391, txt(p391).replace('se ejecutaron las pruebas de validación con los usuarios clave',
                                'se realizaron las pruebas automatizadas y la medición de rendimiento del sistema'))
set_par(chk(408, 'Actividades y duración de proyecto de título 2'), 'Actividades y duración de Proyecto de Título II')
t4 = E[409]
r4 = rows(t4)
assert '11 días' in txt(r4[1]) and '18 días' in txt(r4[2]) and 'Revisión funcional' in txt(r4[6]), 'Tabla 4 inesperada'
set_cell(cells(r4[1])[2], '21 días')
set_cell(cells(r4[2])[2], '12 días')
nueva = clean_clone(r4[5])                  # actividad presente en la carta Gantt (Figura 7) y ausente en la tabla
c = cells(nueva)
for k, v in enumerate(['Validación de usabilidad.', '35 días', '7 de octubre', '10 de noviembre']):
    set_cell(c[k + 1], v)
r4[5].addnext(nueva)
insert_after(t4, note_p('Elaboración propia. Planificación original, con fechas de 2025. Duraciones expresadas en días corridos, contados desde la fecha de comienzo hasta la de fin.'))
insert_after(t3, note_p('Elaboración propia. Planificación original, con fechas de 2025. Duraciones expresadas en días corridos, contados desde la fecha de comienzo hasta la de fin.'))

# =====================================================================
# ALCANCES y LIMITACIONES
set_par(chk(448, 'El presente proyecto tiene como objetivo'),
        'El presente proyecto tiene como objetivo diseñar e implementar un modelo de seguimiento del desempeño de los procesos de '
        'Tecnologías de la Información (TI), materializado en un sistema orientado a la medición de indicadores clave de desempeño (KPI). '
        'El alcance se circunscribe a la Gerencia de TI de AFP Horizonte, nombre ficticio utilizado como caso de referencia para '
        'resguardar la confidencialidad de la organización real.')
insert_after(T_LIMIT,
    new_par(T_LIMIT, '<b>Evidencia de eficiencia:</b> tanto el tiempo del proceso manual como el de uso del sistema son estimaciones del '
                     'autor con supuestos explícitos; ninguno se midió en la operación real de la Gerencia.', bold=False),
    *([] if EXP else [new_par(T_LIMIT, '<b>Validación con expertos:</b> el instrumento de juicio de expertos quedó diseñado (Anexo A), pero no '
                     'se aplicó, por lo que el objetivo específico 7 se declara parcialmente cumplido.', bold=False)]),
    new_par(T_LIMIT, '<b>Evaluación económica:</b> los costos se calcularon con supuestos explícitos de valor hora, tipo de cambio y número '
                     'de usuarios (Tabla 6), que deben reemplazarse por los valores de la organización para una decisión de inversión.', bold=False))

# =====================================================================
# FACTIBILIDAD ECONÓMICA (Tabla 6 con cifras)
set_par(chk(496, 'La factibilidad económica del proyecto'),
        'La factibilidad económica se evaluó comparando el costo de la propuesta con el de una alternativa comercial de inteligencia de '
        'negocios y con el costo del procedimiento manual vigente (Tabla 6). El desarrollo no implica desembolsos por licencias, ya que '
        'se utilizan herramientas de código abierto o gratuitas; su principal costo es el esfuerzo de desarrollo, estimado en 560 '
        'horas-hombre (HH) y valorizado como inversión interna. Como alternativa comercial se consideró Power BI Pro, cuya licencia cuesta '
        'desde abril de 2025 USD 14 por usuario al mes (Microsoft, 2025), a lo que se suma el esfuerzo de preparar los datos e '
        'implementar los informes (Ferrari y Russo, 2016). Dado que no se dispuso de cifras oficiales de la Gerencia, '
        'el cálculo utiliza los supuestos explícitos indicados en la nota de la tabla, que pueden reemplazarse por valores '
        'reales sin alterar el procedimiento. Además, el sistema aprovecha los registros que la Gerencia ya mantiene en Jira, sin '
        'requerir licencias adicionales de esa herramienta (Atlassian, 2025).')
set_par(T_TTITLE, 'Evaluación económica de la propuesta frente a la alternativa comercial')
T6 = build_table(TPL_TBL,
    ['Concepto', 'Supuesto o cálculo', 'Propuesta (CLP)', 'Power BI Pro (CLP)'],
    [['Inversión inicial', 'Propuesta: 560 HH × CLP 10.000. Power BI: 280 HH de preparación de datos e informes × CLP 10.000',
      fmt_clp(DEV), fmt_clp(PBI_IMPL)],
     ['Licencias anuales', 'Propuesta: software libre. Power BI: 10 usuarios × USD 14 × 12 meses × CLP 950', '0', fmt_clp(LIC)],
     ['Mantención anual', '4 HH mensuales × 12 meses × CLP 10.000', fmt_clp(MANT), fmt_clp(MANT)],
     ['Costo total a tres años', 'Inversión inicial + 3 × (licencias + mantención)', fmt_clp(TCO_PROP), fmt_clp(TCO_PBI)],
     ['Costo anual de la consolidación manual', f'{H_TXT} horas mensuales ({MAN_MIN} minutos) × 12 meses × CLP 10.000 por hora',
      fmt_clp(MAN_MIN / 60 * 12 * VH), fmt_clp(MAN_MIN / 60 * 12 * VH)],
     ['Ahorro anual de tiempo', f'({MAN_MIN} − {M}) minutos mensuales × 12 meses × CLP 10.000 por hora', fmt_clp(AHORRO), fmt_clp(AHORRO)],
     ['Ahorro neto anual', 'Ahorro de tiempo − licencias − mantención', fmt_clp(AH_PROP), '−' + fmt_clp(-AH_PBI)],
     ['Recuperación por ahorro de tiempo', 'Inversión inicial / ahorro neto anual',
      'Más de 100 años' if DEV / AH_PROP > 100 else f'{fmt_dec(DEV / AH_PROP)} años', 'No se recupera'],
     ['Recuperación frente a Power BI', 'Diferencia de inversión inicial / licencias anuales evitadas',
      f'{fmt_dec((DEV - PBI_IMPL) / LIC, 2)} años', 'No aplica']],
    [2200, 3662, 1800, 1800])
T_TBL.addprevious(T6)
body.remove(T_TBL)
for p in [T_TLABEL, T_TTITLE] + [p for tr in rows(T6)[:2] for p in tr.iter(q('p'))]:   # evita que el encabezado quede solo al pie de página
    ppr = p.find(q('pPr'))
    if ppr is None:
        ppr = etree.Element(q('pPr')); p.insert(0, ppr)
    if ppr.find(q('keepNext')) is None:
        ppr.insert(1 if ppr.find(q('pStyle')) is not None else 0, etree.Element(q('keepNext')))
set_par(chk(501, 'Nota.'),
        '<i>Nota.</i> Elaboración propia. Valores en pesos chilenos. Supuestos: valor hora de CLP 10.000 para el desarrollo, la '
        'mantención y el trabajo de los analistas; tipo de cambio de CLP 950 por dólar; 10 usuarios (1 gerente, 4 líderes, 4 analistas '
        'y 1 administrador); implementación de Power BI equivalente al 50 % del esfuerzo del proyecto, y mantención de 4 horas mensuales '
        'en ambas alternativas. El ahorro de tiempo se basa en la línea base estimada en el planteamiento del problema y se supone igual en '
        'ambas alternativas. Precio de Power BI Pro según Microsoft (2025).', bold=False)
dif = TCO_PBI - TCO_PROP
cruce = (DEV - PBI_IMPL) / LIC
insert_after(E[501], body_p(
    f'Con estos supuestos, la propuesta exige una inversión inicial mayor (CLP {fmt_dec(DEV/1e6)} millones frente a CLP '
    f'{fmt_dec(PBI_IMPL/1e6)} millones), pero no tiene costos de licencia, por lo que su costo total a tres años es de CLP '
    f'{fmt_dec(TCO_PROP/1e6, 2)} millones frente a CLP {fmt_dec(TCO_PBI/1e6, 2)} millones de la alternativa comercial, es decir, un '
    f'{round(dif/TCO_PBI*100)} % menor. El costo acumulado de ambas opciones se iguala a los {fmt_dec(cruce, 2)} años y, desde entonces, '
    f'la diferencia aumenta en CLP {fmt_dec(LIC/1e6)} millones por año. Esta ventaja a tres años se mantiene mientras implementar la '
    f'alternativa comercial requiera más de {round(PBI_MIN_HH)} HH y disminuye si el número de usuarios es menor.'),
    body_p(
    f'Respecto de la situación actual, el ahorro de tiempo estimado es de unas {round((MAN_MIN - M) / 5)} horas anuales, equivalentes a CLP '
    f'{fmt_clp(AHORRO)}, monto que apenas supera el costo de mantención. Por sí solo, este ahorro no permite recuperar la inversión: para '
    f'lograrlo en tres años, el sistema tendría que evitar cerca de {round(H_REC3)} horas mensuales de trabajo manual. En consecuencia, bajo '
    'los supuestos declarados, la conveniencia económica de la propuesta se sostiene frente a la contratación de una alternativa comercial, '
    'y no por las horas ahorradas. Frente al proceso manual, su aporte está en la trazabilidad, la oportunidad de la información y la '
    'menor exposición a errores, que esta evaluación no valoriza.'))

# =====================================================================
# MARCO TEÓRICO: citas y discusión bibliográfica
p531 = chk(531, 'La aplicación de este enfoque')
set_par(p531, txt(p531).rstrip().rstrip('.') + ' (Axelos, 2019).')
insert_after(chk(539, 'Para que un indicador sea efectivo'), body_p(
    'Desde una perspectiva crítica, Parmenter (2015) advierte que muchas organizaciones denominan KPI a indicadores de resultado que '
    'informan lo ocurrido sin orientar la acción, y distingue entre indicadores clave de resultado, indicadores de desempeño e '
    'indicadores clave de desempeño. Marr (2012), en cambio, adopta una noción más amplia del término, centrada en la utilidad del '
    'indicador para la gestión. En este trabajo, los once indicadores corresponden a indicadores operativos de proceso definidos por la '
    'propia Gerencia; su carácter accionable proviene de que cada uno se evalúa frente a una meta y se asocia a un responsable al que '
    'el sistema notifica las desviaciones.'))
p546 = chk(546, 'Para alimentar estos sistemas')
set_par(p546, txt(p546).rstrip().rstrip('.') + ' (Kimball y Ross, 2013).')
insert_after(chk(547, 'Según Kimball y Ross (2013)'), body_p(
    'En cuanto a la forma de organizar el repositorio, la literatura presenta dos enfoques. Kimball y Ross (2013) proponen modelos '
    'dimensionales en estrella, orientados a la consulta y construidos por áreas de negocio, mientras que Inmon (2005) plantea un '
    'repositorio corporativo normalizado del cual se derivan después los modelos para cada área. Para un volumen acotado como el de '
    'este caso, con once indicadores de series mensuales, el presente trabajo adopta un modelo relacional normalizado hasta la 3FN, '
    'más cercano al planteamiento de Inmon, y conserva el ciclo de vida de Kimball como marco metodológico. Esta decisión privilegia '
    'la integridad referencial y la trazabilidad de cada medición por sobre el rendimiento en consultas analíticas masivas, que no es '
    'un requisito crítico en este contexto.'))

# =====================================================================
# ESTADO DEL ARTE
p569 = chk(569, 'Históricamente, la gestión del desempeño')
set_par(p569, txt(p569).replace('la literatura reciente sugiere un cambio de paradigma hacia modelos proactivos y automatizados',
                                'los marcos de referencia promueven un cambio hacia modelos proactivos y automatizados'))
insert_after(chk(573, 'Asimismo, estudios sobre usabilidad'),
    head_p('Experiencias aplicadas en la medición del desempeño de servicios de TI'),
    body_p('La medición del desempeño de los procesos de gestión de servicios de TI cuenta con experiencias aplicadas comparables a la '
           'de este trabajo. Lahtela et al. (2010) observan que ITIL define numerosas métricas, pero ofrece poca orientación para '
           'implementar la medición en la práctica; para abordarlo, desarrollaron junto a un gran proveedor finlandés de servicios de TI '
           'un sistema de medición que calcula los indicadores de los procesos de soporte, entre ellos la gestión de incidentes. En el '
           'sector financiero, Spremić et al. (2008) documentan la implementación de ITIL en una institución croata de servicios '
           'financieros y la vinculación de la gestión de los servicios de TI con la medición del desempeño de los procesos de negocio, '
           'un contexto cercano al de una administradora de fondos de pensiones.'),
    body_p('A escala de industria, Marrone y Kolbe (2011), a partir de una encuesta a 491 organizaciones, encontraron que los beneficios '
           'percibidos y el número de procesos implementados aumentan con la madurez en la adopción de ITIL, mientras que los desafíos '
           'disminuyen. Sin embargo, Gacenga et al. (2010), al comparar estudios de Australia, el Reino Unido y Estados Unidos, '
           'constataron un conocimiento limitado de los marcos de medición del desempeño entre las organizaciones que gestionan servicios '
           'de TI. En conjunto, estas experiencias muestran que la medición sistemática de los procesos aporta valor, pero que su '
           'implementación práctica sigue siendo una dificultad, especialmente para gerencias que no cuentan con plataformas comerciales '
           'de medición; en ese espacio se sitúa la propuesta de este trabajo.'),
    body_p('Existen también casos recientes de dashboards aplicados a procesos de servicio. Herrera Yallico (2022) implementó en un centro de '
           'servicios al contribuyente de Lima un dashboard en Power BI, construido con el enfoque de Kimball, y reportó una reducción de '
           '84,61 % en el tiempo de generación de reportes y una mejora de 9,30 % en el tiempo promedio de atención. En Chile, La Fuente '
           'Reyes (2024) diseñó dashboards en Power BI para tres procesos operativos de la empresa Prepago Los Héroes, entre ellos la gestión '
           'de reclamos, como base para estandarizar el consumo de datos, sin incluir su implementación. Ambos casos muestran la '
           'aplicabilidad de este tipo de soluciones a procesos de servicio, aunque dependen de una plataforma comercial y ninguno aborda '
           'de manera específica los procesos de gestión de servicios de TI.'))
set_par(chk(575, 'Tendencias en integración de datos'), 'Integración de datos basada en código')
set_par(chk(576, 'En el campo de la ingeniería de datos'),
        'En el campo de la ingeniería de datos, junto a las herramientas ETL tradicionales basadas en interfaces gráficas, se han '
        'consolidado enfoques basados en código, en los que la extracción y la transformación se programan en lenguajes de propósito '
        'general. Python cuenta para ello con bibliotecas maduras de manipulación y cálculo de datos (Harris et al., 2020; McKinney, 2017).')
set_par(chk(577, 'Este enfoque se alinea'),
        'Este enfoque permite aplicar a los flujos de datos prácticas de ingeniería de software como la modularidad, el control de '
        'versiones y las pruebas automatizadas, y procesar la información sin costo de licencia, lo que ofrece una alternativa frente a '
        'plataformas propietarias; frameworks como Dash muestran, además, que es posible construir aplicaciones analíticas completas '
        'desde el mismo lenguaje (Plotly Technologies Inc., 2023).')
set_par(chk(580, 'Si bien la Inteligencia Artificial'),
        'Si bien la inteligencia artificial (IA) y el análisis predictivo representan la frontera actual de la gestión tecnológica, su '
        'adopción depende de la calidad de los datos disponibles. Sambasivan et al. (2021) documentan cómo los problemas de calidad que '
        'se originan en la definición y la recolección de los datos se propagan y amplifican a lo largo de los sistemas de aprendizaje '
        'automático, por lo que sin una base de datos limpia, estructurada y confiable una iniciativa de IA carece de sustento.')
p581 = chk(581, 'En este sentido, proyectos de centralización')
set_par(p581, txt(p581).replace('es el prerrequisito técnico indispensable', 'constituye un prerrequisito técnico'))
insert_after(chk(584, 'Finalmente, frente a un mercado'), body_p(
    'Cabe precisar que el prototipo de este trabajo se alojó en Supabase, una plataforma en la nube. Se trata de una decisión de la '
    'fase de desarrollo y evaluación, que permitió disponer de un motor PostgreSQL operativo sin instalarlo en cada equipo, y no de '
    'la arquitectura objetivo: el modelo de datos utiliza PostgreSQL estándar, el acceso a la base de datos se concentra en un único '
    'módulo (db.py) y la información almacenada corresponde a mediciones agregadas por indicador y período, además de los datos de las '
    'cuentas de usuario (nombre y correo), que deben tratarse conforme a la normativa de protección de datos. La '
    'operación productiva puede trasladarse a un servidor PostgreSQL de la propia organización, modificando solo ese módulo, con lo que '
    'se mantienen la soberanía de los datos y el control de costos que motivan el enfoque <i>on-premise</i>.'))
set_par(chk(585, 'La literatura reconoce una brecha'),
        'El conocimiento limitado de los marcos de medición del desempeño que constatan Gacenga et al. (2010) sugiere la necesidad de '
        'modelos de referencia que permitan a las gerencias de TI medianas construir sus propias herramientas de seguimiento con '
        'tecnologías de código abierto. Este proyecto aborda esa necesidad mediante un modelo y una arquitectura que equilibran la '
        'independencia tecnológica, el bajo costo de implementación y la adaptabilidad a procesos específicos.')

# =====================================================================
# DESARROLLO: coherencia
p606 = chk(606, 'Esto se llevó a cabo')
set_par(p606, txt(p606).replace('Cada fase fue documentada y validada con los equipos involucrados',
                                'Cada fase fue documentada'))
p799 = chk(799, 'En esta etapa se utilizó el prototipo')
set_par(p799, 'Como referencia de diseño se utilizó un prototipo de interfaz preexistente en la Gerencia de TI de AFP Horizonte, que '
              'representaba de manera visual la interacción del usuario con los módulos de seguimiento de procesos de TI. A partir de '
              'él se validaron la disposición de los elementos, la navegabilidad y la legibilidad de los indicadores clave de desempeño '
              '(KPI), y se construyó el prototipo propio que se describe a continuación.')

p991 = chk(991, 'La arquitectura fue diseñada')
viejo = ('construir una solución modular, escalable y capaz de automatizar el flujo completo de datos asociado a los indicadores clave de '
         'desempeño (KPI), desde su captura hasta su visualización final')
assert viejo in txt(p991)
set_par(p991, txt(p991).replace(viejo, 'dar soporte al modelo de seguimiento del desempeño propuesto, es decir, sostener el ciclo completo de '
        'control de los indicadores clave de desempeño (KPI), desde la definición de sus metas hasta la acción sobre las desviaciones'))
insert_after(chk(992, 'La arquitectura se organiza'), body_p(
    'Cada capa sostiene componentes específicos de ese modelo. La capa de almacenamiento conserva la definición del desempeño, es decir, el '
    'catálogo de indicadores, sus metas y su historial; la capa de procesamiento realiza la captura, la validación, el cálculo y la '
    'evaluación de las mediciones; la capa de aplicación controla el acceso por perfil y gestiona las alertas y los reportes que activan la '
    'retroalimentación; y la capa de presentación entrega a cada nivel de decisión la vista que le corresponde. De este modo, la '
    'arquitectura responde al ciclo de control del desempeño y no solo a la automatización de la carga de datos.'))

# Notas de las Tablas 11 a 14 (origen de las metas)
for i in (741, 737, 732, 728):
    insert_after(E[i], note_p('Elaboración propia a partir del levantamiento institucional KPIs_TI_Procesos_v2.xlsx. La columna '
                              '«Estándar» contiene la meta con que el sistema evalúa cada indicador.'))
for i in (633, 657, 688, 720):
    insert_after(E[i], note_p('Elaboración propia a partir de los procedimientos internos de la Gerencia de TI de AFP Horizonte.'))
for i in (207, 763, 775):
    insert_after(E[i], note_p('Elaboración propia.'))

# =====================================================================
# PRUEBAS: comparación con el proceso manual
red_txt = f'{round(RED)} %'
insert_after(chk(1227, 'Nota.'),
    head_p('Comparación con el proceso manual'),
    body_p('El efecto sobre la eficiencia se estimó comparando la línea base del proceso manual, descrita en el planteamiento del problema, '
           f'con el tiempo de uso del sistema. Elaborar el reporte mensual requiere cuatro cargas de archivo, una por proceso, para las que '
           f'se supuso un total de {M} minutos de interacción del usuario; el procesamiento de cada archivo toma en promedio 1,006 segundos, '
           f'según la medición de la Tabla 25. Frente a los {MAN_MIN} minutos estimados del procedimiento manual, esto representa una '
           f'reducción de {red_txt}.'),
    body_p(f'Esta estimación supera la meta de {META} % fijada en el objetivo general, pero no incluye el tiempo de preparar los archivos con '
           f'el formato del Anexo B. La meta se mantiene siempre que esa preparación tome menos de {MARGEN} minutos en total para los cuatro '
           'procesos. El resultado es, por lo tanto, una proyección que debe confirmarse con una medición en la operación real de la Gerencia.'))

# =====================================================================
# VALIDACIÓN CON EXPERTOS
set_par(chk(1245, 'Para completar la validación'),
        f'Para la validación conceptual comprometida en el objetivo específico 7 se {"aplicó" if EXP else "diseñó"} un instrumento de juicio de expertos (Anexo A) '
        'que evalúa ocho criterios en una escala de 1 (muy en desacuerdo) a 5 (muy de acuerdo): la pertinencia de los indicadores, la '
        'fidelidad de las fórmulas, la claridad de las visualizaciones, la utilidad para la toma de decisiones, la adecuación de las '
        'alertas, la usabilidad, la adecuación a los perfiles y la factibilidad de adopción.')
ne = ph('n_expertos', 'n.º')
exps = P.get('expertos') or []
perfil = ('; '.join(exps)) if exps else '<hl>[completar: cargo y años de experiencia de cada experto]</hl>'
crit = ['Pertinencia', 'Fidelidad', 'Claridad', 'Utilidad', 'Alertas', 'Usabilidad', 'Perfiles', 'Adopción']
punt = P.get('puntajes')  # {criterio: [e1,e2,e3]}
filas = []
proms = []
for cr in crit:
    v = (punt or {}).get(cr)
    if v:
        pr = sum(v) / len(v)
        proms.append(pr)
        filas.append([cr] + [fmt_dec(x, 0) for x in v] + [fmt_dec(pr), 'Aceptado' if pr >= 4 else 'No aceptado'])
    else:
        filas.append([cr, HL + '–</hl>', HL + '–</hl>', HL + '–</hl>', HL + '–</hl>', HL + '–</hl>'])
filas.append(['<b>Promedio general</b>', '', '', '',
              f'<b>{fmt_dec(sum(proms)/len(proms))}</b>' if len(proms) == len(crit) else HL + '–</hl>', ''])
T28 = build_table(TPL_TBL, ['Criterio', 'Experto 1', 'Experto 2', 'Experto 3', 'Promedio', 'Resultado'], filas,
                  [2062, 1250, 1250, 1250, 1550, 2100])
if not EXP:
    insert_after(E[1245], body_p(
        'Al cierre de este informe el instrumento no se ha aplicado, por lo que no se presentan resultados y el objetivo específico 7 se declara '
        'parcialmente cumplido: la validación técnica se realizó mediante las pruebas automatizadas, la medición de rendimiento y la '
        'trazabilidad de los requisitos, mientras que la validación conceptual por expertos queda pendiente. Su aplicación considera al menos '
        'tres expertos en gestión de servicios de TI o en inteligencia de negocios, una demostración guiada del sistema y la aceptación de '
        'cada criterio con un promedio igual o superior a 4,0.'))
else:
  insert_after(E[1245],
    body_p(f'El instrumento se aplicó a {ne} expertos con experiencia en gestión de servicios de TI o en inteligencia de negocios ({perfil}), '
           'tras una demostración guiada del sistema en la que se recorrieron los perfiles Gerente, Líder y Analista. Cada experto '
           'calificó los criterios de forma individual y registró sus observaciones. Se consideró aceptado un criterio cuando su promedio '
           'fue igual o superior a 4,0, umbral comprometido en el objetivo específico 7. La Tabla 28 resume los resultados.'),
    tlabel_p('Tabla 28'), ttitle_p('Resultados del juicio de expertos por criterio'), T28,
    note_p('Elaboración propia a partir de los instrumentos aplicados (Anexo A). Escala de 1 (muy en desacuerdo) a 5 (muy de acuerdo); '
           'un criterio se considera aceptado con un promedio igual o superior a 4,0.'),
    body_p(P.get('analisis_expertos') or '<hl>[completar tras la aplicación: criterios mejor y peor evaluados, principales observaciones '
                                          'de los expertos y ajustes que se derivan de ellas]</hl>'))

# =====================================================================
# CONCLUSIONES (ajustadas a la evidencia)
set_par(chk(1272, 'El desarrollo del presente proyecto'),
        'El desarrollo del presente proyecto permitió diseñar e implementar un modelo de seguimiento del desempeño para la Gerencia de '
        'TI de AFP Horizonte, materializado en un sistema web de cálculo y visualización de indicadores clave de desempeño (KPI). La meta de '
        f'reducir en al menos un {META} % el tiempo de elaboración del reporte mensual se cumple según la estimación realizada, pero está '
        'pendiente de confirmarse en la operación real.')
set_par(chk(1273, 'En primer lugar'),
        'En primer lugar, se sistematizaron once indicadores para los procesos de Gestión de Cambios, Incidentes, Requerimientos y '
        'Demanda. La definición formal de sus fórmulas y metas en fichas técnicas entrega un criterio común y explícito '
        'para evaluar el desempeño de los cuatro procesos.')
set_par(chk(1274, 'Respecto a la solución técnica'),
        'Respecto de la solución técnica, la arquitectura en capas permitió transformar archivos planos dispersos en información '
        'estructurada y trazable. La carga y el procesamiento de un archivo mensual se resuelven en alrededor de un segundo. Se estima que '
        f'la elaboración del reporte mensual pasa de {H_TXT} horas a unos {M} minutos de carga, una reducción de {red_txt} que no incluye la '
        'preparación de los archivos. En términos económicos, la propuesta resulta conveniente frente a una alternativa comercial bajo los '
        'supuestos declarados, pero el ahorro de horas no permite por sí solo recuperar la inversión.')
set_par(chk(1275, 'La construcción del Dashboard'),
        'La interfaz web entrega a cada perfil una lectura del estado de los procesos mediante un sistema de semáforos y gráficos de '
        'tendencia, y el módulo de alertas dirige la atención hacia las desviaciones y su responsable, lo que puede favorecer una gestión más '
        'proactiva. Sin embargo, la usabilidad (RNF5) se cumplió solo parcialmente, ya que en pantallas angostas el encabezado se '
        'superpone a las pestañas.')
set_par(chk(1276, 'Finalmente, la batería'),
        'La batería de 201 pruebas automatizadas y la trazabilidad de los requisitos confirmaron el funcionamiento de la lógica '
        'implementada sobre mediciones efectivas del levantamiento y mediciones simuladas. Los diez requisitos funcionales quedaron '
        'implementados, pero no todos los requisitos no funcionales pudieron demostrarse: la disponibilidad (RNF2) y la confiabilidad '
        '(RNF9) no se verificaron, porque exigen una infraestructura productiva fuera del alcance del prototipo, y la usabilidad (RNF5) y '
        'la portabilidad (RNF7) se cumplieron parcialmente (Tabla 27). '
        + (P.get('conclusion_expertos') or '') if EXP else
        'La batería de 201 pruebas automatizadas y la trazabilidad de los requisitos confirmaron el funcionamiento de la lógica '
        'implementada sobre mediciones efectivas del levantamiento y mediciones simuladas. Los diez requisitos funcionales quedaron '
        'implementados, pero no todos los requisitos no funcionales pudieron demostrarse: la disponibilidad (RNF2) y la confiabilidad '
        '(RNF9) no se verificaron, porque exigen una infraestructura productiva fuera del alcance del prototipo, y la usabilidad (RNF5) y '
        'la portabilidad (RNF7) se cumplieron parcialmente (Tabla 27). El objetivo específico 7 también se cumplió de forma parcial, ya que '
        'el instrumento de juicio de expertos quedó diseñado, pero no aplicado.')
set_par(chk(1277, 'En respuesta a la pregunta'),
        'En respuesta a la pregunta de investigación, el trabajo muestra que un modelo de seguimiento basado en inteligencia de negocios '
        'puede contribuir a la gestión del desempeño al centralizar el cálculo de los indicadores, reducir la consolidación manual de planillas '
        'y entregar a cada perfil una lectura del estado de los procesos, con alertas que dirigen la atención hacia las desviaciones. No '
        'obstante, la mejora en eficiencia es una estimación basada en supuestos explícitos, el modelo no ha sido evaluado por expertos, y 5 de los 11 indicadores del alcance se evaluaron con mediciones simuladas por no contar con registros en el '
        'levantamiento; además, la disponibilidad y la confiabilidad no se verificaron, y la usabilidad y la portabilidad quedaron '
        'parciales. Estas condiciones deberán abordarse en la etapa de adopción del sistema.')

# =====================================================================
# Figuras y tablas: títulos y notas en formato APA 7
TITLES = {279: 'Vista de contexto del sistema (C1)', 294: 'Vista de contenedores del sistema (C2)',
          307: 'Vista de componentes de la API REST (C3)', 403: 'Cronograma de Proyecto de Título I',
          420: 'Cronograma de Proyecto de Título II: integración y consolidación de datos',
          426: 'Cronograma de Proyecto de Título II: desarrollo del entorno web y dashboards',
          437: 'Cronograma de Proyecto de Título II: validación y pruebas',
          803: 'Prototipo de interfaz preexistente en AFP Horizonte', 813: 'Logotipo ficticio de AFP Horizonte',
          867: 'Extensión «Open in Browser» instalada en Visual Studio Code',
          871: 'Uso de la extensión «Open in Browser» en Visual Studio Code',
          880: 'Pantalla de inicio de sesión del prototipo', 888: 'Panel de control del gerente en el prototipo',
          893: 'Panel de control del gerente para Gestión de Incidentes: tiempo medio de resolución',
          936: 'Estructura de la tabla Rol', 941: 'Estructura de la tabla Usuario', 946: 'Estructura de la tabla Proceso_TI',
          952: 'Estructura de la tabla Indicador_KPI', 957: 'Estructura de la tabla Meta_KPI',
          974: 'Estructura de la tabla Resultado_KPI', 979: 'Estructura de la tabla Fuente_Dato'}
for i, t in TITLES.items():
    assert re.match(r'^(Tabla|Figura) \d+$', txt(E[i-1]).strip()), i
    set_par(E[i], t)
NOTES = {629: 'Elaboración propia en Bizagi Modeler a partir de los procedimientos internos de la Gerencia de TI de AFP Horizonte.',
         653: 'Elaboración propia en Bizagi Modeler a partir de los procedimientos internos de la Gerencia de TI de AFP Horizonte.',
         684: 'Elaboración propia en Bizagi Modeler a partir de los procedimientos internos de la Gerencia de TI de AFP Horizonte.',
         716: 'Elaboración propia en Bizagi Modeler a partir de los procedimientos internos de la Gerencia de TI de AFP Horizonte.',
         805: 'Prototipo de interfaz preexistente en la Gerencia de TI de AFP Horizonte, con la identidad institucional anonimizada.',
         815: 'Logotipo ficticio de elaboración propia, creado para resguardar la identidad de la institución.',
         828: 'Captura de pantalla de la página oficial de descarga de Visual Studio Code (Microsoft, s. f.).',
         833: 'Captura de pantalla del instalador de Visual Studio Code. Elaboración propia.',
         844: 'Captura de pantalla de Visual Studio Code tras su instalación. Elaboración propia.',
         869: 'Captura de pantalla de la extensión Open in Browser en Visual Studio Code. Elaboración propia.',
         873: 'Captura de pantalla del procedimiento para abrir un archivo HTML en el navegador desde Visual Studio Code: clic '
              'derecho sobre el archivo y opción «Open in Default Browser». Elaboración propia.',
         882: 'Captura de pantalla del prototipo. Elaboración propia.',
         890: 'Captura de pantalla del prototipo con datos simulados. Elaboración propia.',
         895: 'Captura de pantalla del prototipo con datos simulados. Elaboración propia.',
         405: 'Elaboración propia.', 423: 'Elaboración propia.', 429: 'Elaboración propia.', 440: 'Elaboración propia.',
         929: 'Elaboración propia.', 162: 'Adaptado de los registros internos de la Gerencia de TI de AFP Horizonte.',
         938: 'Elaboración propia. Un rol puede asociarse a múltiples usuarios (relación 1:N).',
         943: 'Elaboración propia. Cada usuario pertenece a un único rol (relación N:1).',
         948: 'Elaboración propia. Un usuario puede administrar varios procesos (relación 1:N).',
         954: 'Elaboración propia. Un proceso puede tener varios KPI (relación 1:N).',
         959: 'Elaboración propia. Un KPI puede registrar varias metas, de las cuales solo una está vigente (relación 1:N).',
         976: 'Elaboración propia. Un KPI tiene múltiples resultados (relación 1:N).',
         981: 'Elaboración propia. Una fuente puede generar muchos resultados (relación 1:N).'}
for i, t in NOTES.items():
    assert txt(E[i]).strip().startswith('Nota.'), i
    set_par(E[i], f'<i>Nota.</i> {t}', bold=False)

# normalización global: rótulos en negrita, títulos en cursiva sin punto final, notas «Nota.» en cursiva
cap = re.compile(r'^(Tabla|Figura) ([A-D]?\d+)$')
allp = [e for e in body.iter(q('p'))]
for k, p in enumerate(allp):
    t = txt(p).strip()
    if cap.match(t) and p.getparent().tag == q('body'):
        set_run_flags(p, bold=True, italic=False)
        nxt = p.getnext()
        if nxt is not None and nxt.tag == q('p') and txt(nxt).strip():
            tt = txt(nxt).strip().rstrip('.').strip()
            set_par(nxt, tt, bold=False, italic=True)
    elif t.startswith('Nota.') and p.getparent().tag == q('body'):
        rest = t[len('Nota.'):].strip()
        if not rest.endswith('.'):
            rest += '.'
        base = first_rpr(p)
        set_par(p, [('Nota.', frozenset({'i'})), (' ' + rest, frozenset())], base_rpr=base, bold=False, italic=False)
        # «Nota.» en cursiva (sobrescribe el italic=False del primer segmento)
        r0 = p.findall(q('r'))[0]
        rp = r0.find(q('rPr'))
        if rp is None:
            rp = etree.SubElement(r0, q('rPr')); r0.insert(0, rp)
        from lib_docx import _set_flag
        _set_flag(rp, 'i', True)

# =====================================================================
# BIBLIOGRAFÍA (APA 7, orden alfabético)
REFS = open(__import__('os').path.join(__import__('os').path.dirname(__file__), 'refs.txt'), encoding='utf8').read().strip().split('\n')
first_ref = chk(1307, 'Axelos. (2019)')
last_ref = chk(1361, 'Yigitbasioglu')
T_REF = clean_clone(E[1360])
idx0 = list(body).index(first_ref)
idx1 = list(body).index(last_ref)
for el in list(body)[idx0:idx1 + 1]:
    body.remove(el)
anchor = chk(1306, 'BIBLIOGRAF')
new_refs = [new_par(T_REF, r) for r in REFS if r.strip()]
insert_after(anchor, *new_refs)

# =====================================================================
# ANEXOS
def anexo_head(t):
    return new_par(T_H3, t)

pb = lambda: clean_clone(T_PAGEBREAK)
ANX = [new_par(T_H2, 'ANEXOS')]
ANX += [anexo_head('Anexo A. Instrumento de validación por juicio de expertos'),
        body_p('El siguiente instrumento permite que expertos en gestión de TI y en inteligencia de negocios evalúen el sistema después de '
               'una demostración guiada. Cada criterio se califica de 1 (muy en desacuerdo) a 5 (muy de acuerdo), y el experto puede '
               'agregar observaciones.'),
        tlabel_p('Tabla A1'), ttitle_p('Criterios del instrumento de validación'),
        build_table(TPL_TBL, ['Criterio', 'Afirmación evaluada', 'Puntaje (1 a 5)'],
                    [['Pertinencia', 'Los once indicadores representan adecuadamente el desempeño de los cuatro procesos.', ''],
                     ['Fidelidad', 'Las fórmulas implementadas corresponden a las fichas técnicas de cada indicador.', ''],
                     ['Claridad', 'Las visualizaciones permiten interpretar con rapidez el estado de los procesos.', ''],
                     ['Utilidad', 'La información presentada apoya la toma de decisiones de la Gerencia de TI.', ''],
                     ['Alertas', 'Las alertas identifican correctamente las desviaciones y a su responsable.', ''],
                     ['Usabilidad', 'La navegación entre vistas es intuitiva y no requiere capacitación extensa.', ''],
                     ['Perfiles', 'Cada perfil accede a la información que corresponde a su nivel de responsabilidad.', ''],
                     ['Adopción', 'El sistema podría incorporarse a la operación de la Gerencia con ajustes menores.', '']],
                    [1900, 5562, 2000]),
        note_p('Elaboración propia. Datos del experto: nombre, cargo, años de experiencia en gestión de TI o inteligencia de negocios, '
               'fecha y firma. El instrumento se aplica a un mínimo de tres expertos y se reporta el promedio por criterio.'),
        pb(),
        anexo_head('Anexo B. Formato de los archivos de carga'),
        body_p('Los archivos de carga son CSV separados por coma y codificados en UTF-8, o planillas Excel (.xlsx) con las mismas columnas. '
               'La columna periodo usa el formato AAAA-MM. La Tabla B1 detalla las columnas de cada proceso.'),
        tlabel_p('Tabla B1'), ttitle_p('Columnas obligatorias de los archivos de carga por proceso'),
        build_table(TPL_TBL, ['Proceso', 'Columnas', 'Indicadores que calcula'],
                    [['Gestión de Cambios TI', 'periodo, cambios_solicitados, cambios_aceptados, cambios_urgentes, cambios_implementados, '
                      'cambios_revertidos, cambios_error_certificacion', 'Los cuatro de la Tabla 11'],
                     ['Gestión de Incidentes TI', 'periodo, incidentes_creados, incidentes_cerrados, horas_totales_resolucion',
                      'Los dos de la Tabla 13'],
                     ['Gestión de Requerimientos TI', 'periodo, requerimientos_cerrados, requerimientos_rechazados, '
                      'dias_totales_resolucion, requerimientos_dentro_sla', 'Los tres de la Tabla 12'],
                     ['Gestión de la Demanda TI', 'periodo, solicitudes_totales, dias_totales_evaluacion, solicitudes_dentro_sla',
                      'Los dos de la Tabla 14']],
                    [2300, 4862, 2300]),
        note_p('Elaboración propia a partir del módulo etl.py y de las plantillas de docs/plantillas del repositorio del proyecto.'),
        pb(),
        anexo_head('Anexo C. Servicios de la API REST'),
        tlabel_p('Tabla C1'), ttitle_p('Servicios expuestos por la API REST'),
        build_table(TPL_TBL, ['Método', 'Ruta', 'Descripción'],
                    [['GET', '/api/salud', 'Estado de la conexión con la base de datos'],
                     ['POST', '/api/login', 'Autenticación; devuelve el token de sesión'],
                     ['GET', '/api/sesion', 'Datos del usuario autenticado'],
                     ['GET', '/api/procesos', 'Procesos de TI registrados'],
                     ['GET', '/api/kpis', 'Indicadores con valor, estado, histórico y proyección'],
                     ['GET', '/api/resumen', 'Cumplimiento promedio por proceso'],
                     ['GET', '/api/alertas', 'Indicadores fuera de meta'],
                     ['POST', '/api/notificar', 'Emisión de una alerta al responsable del proceso'],
                     ['GET', '/api/notificaciones', 'Historial de notificaciones emitidas'],
                     ['POST', '/api/carga', 'Carga de un archivo y ejecución del ETL'],
                     ['GET', '/api/cargas', 'Historial de cargas con su trazabilidad'],
                     ['GET', '/api/exportar', 'Exportación de resultados en CSV'],
                     ['GET', '/api/reporte', 'Reporte consolidado en PDF'],
                     ['POST', '/api/incidencias', 'Registro de una incidencia técnica'],
                     ['GET', '/api/incidencias', 'Incidencias reportadas'],
                     ['GET', '/api/conectores', 'Estado de las fuentes externas'],
                     ['POST', '/api/sincronizar', 'Extracción directa desde Jira']],
                    [1400, 2900, 5162]),
        note_p('Elaboración propia. Salvo /api/salud y /api/login, todos los servicios exigen un token de sesión válido.'),
        pb(),
        anexo_head('Anexo D. Evidencia de la medición de rendimiento'),
        body_p('Los tiempos de la Tabla 25 se obtuvieron con un script que ejecuta cada operación contra la API en tres repeticiones y '
               'registra el tiempo mínimo, promedio y máximo. Los tiempos incluyen la latencia de red hacia la base de datos alojada en '
               'Supabase. La Tabla D1 presenta el registro completo.'),
        tlabel_p('Tabla D1'), ttitle_p('Registro completo de la medición de rendimiento'),
        build_table(TPL_TBL, ['Operación', 'Mínimo', 'Promedio', 'Máximo'],
                    [['Autenticación', '0,544 s', '0,568 s', '0,590 s'],
                     ['Consulta de KPI (procesos críticos)', '0,748 s', '0,785 s', '0,844 s'],
                     ['Consulta de KPI (catálogo completo)', '0,748 s', '0,811 s', '0,880 s'],
                     ['Resumen por proceso', '0,801 s', '0,980 s', '1,217 s'],
                     ['Consulta de alertas', '0,821 s', '0,867 s', '0,947 s'],
                     ['Carga y procesamiento ETL', '0,853 s', '1,006 s', '1,264 s'],
                     ['Exportación CSV', '0,844 s', '1,091 s', '1,394 s'],
                     ['Generación de reporte', '1,554 s', '1,636 s', '1,743 s']],
                    [3862, 1800, 1900, 1900]),
        note_p('Elaboración propia a partir del archivo docs/evidencia/medicion_rendimiento.txt del repositorio del proyecto. Umbral '
               'del requisito RNF1: 10 segundos por operación.')]
insert_after(T_PAGEBREAK, *ANX)


# =====================================================================
# AJUSTES PUNTUALES DE COHERENCIA (reemplazos que conservan el formato del párrafo)
def sub(viejo, nuevo):
    n = 0
    for p in body.iter(q('p')):
        if viejo not in txt(p):
            continue
        ts = [t for t in p.iter(q('t'))]
        full = ''.join(t.text or '' for t in ts)
        a = full.index(viejo); b = a + len(viejo); pos = 0; puesto = False
        for t in ts:
            x = t.text or ''; ini, fin = pos, pos + len(x); pos = fin
            if fin <= a or ini >= b:
                continue
            izq = x[:max(0, a - ini)]; der = x[b - ini:] if fin > b else ''
            t.text = izq + ('' if puesto else nuevo) + der
            t.set(XMLNS + 'space', 'preserve')
            puesto = True
        n += 1
    assert n == 1, (n, viejo)

for i in (226, 267, 998, 1008):              # saltos de línea manuales dentro de un párrafo justificado
    for br in list(E[i].iter(q('br'))):
        r = br.getparent(); k = list(r).index(br); r.remove(br)
        t = etree.Element(q('t')); t.text = ' '; t.set(XMLNS + 'space', 'preserve'); r.insert(k, t)
    ts = [t for t in E[i].iter(q('t'))]      # evita espacios dobles
    for a, b in zip(ts, ts[1:]):
        if (a.text or '').endswith(' ') and (b.text or '').startswith(' '):
            b.text = b.text[1:]

sub('Sin embargo, en muchas de ellas la gestión del desempeño todavía se realiza', 'Sin embargo, en casos como el que aborda este trabajo la gestión del desempeño todavía se realiza')
sub('Al respecto, la literatura especializada en Business Intelligence (BI) y marcos como ITIL 4 subrayan que la automatización en la '
    'visualización de datos es clave para mejorar la precisión y fortalecer la toma de decisiones fundamentadas.',
    'Al respecto, la literatura sobre inteligencia de negocios (Moss y Atre, 2003; Watson, 2009) y marcos como ITIL 4 (Axelos, 2019) destacan '
    'el valor de contar con información integrada y con una medición continua para la toma de decisiones.')
sub('El sistema de seguimiento y visualización de KPI se implementa en la Gerencia', 'El sistema de seguimiento y visualización de KPI está diseñado para la Gerencia')
sub('herramientas de bajo costo y alta disponibilidad', 'herramientas de bajo costo y código abierto')
sub('Capa de datos:', 'Capa de almacenamiento:')
sub('pues responde a una necesidad crítica y explícita de la Gerencia de TI:', 'pues responde a una necesidad identificada en el diagnóstico de la Gerencia de TI:')
sub('ofreciendo una interfaz web intuitiva que minimiza la curva de aprendizaje y la resistencia al cambio.',
    'con una interfaz web organizada por perfil; su facilidad de uso debe confirmarse con los usuarios de la Gerencia.')
sub('la automatización de la limpieza de datos libera horas productivas de los analistas, permitiéndoles reenfocar sus esfuerzos en tareas de '
    'análisis estratégico en lugar de procesamiento manual, lo que mejora la eficiencia general del área.',
    f'la automatización del cálculo puede liberar parte del tiempo de los analistas, estimada en unas {round((MAN_MIN - M) / 5)} horas anuales, para '
    'tareas de análisis en lugar de procesamiento manual.')
sub('y entra en vigencia el 1 de diciembre de 2026', 'y cuya entrada en vigencia se fijó para el 1 de diciembre de 2026')
sub('(Ministerio Secretaría General de la Presidencia, 1998)', '(Ministerio Secretaría General de la Presidencia, 1999)')
sub('Existe plena factibilidad administrativa, dado que el proyecto cuenta con el patrocinio de la jefatura de la Gerencia de TI, facilitando el '
    'acceso a la información y la validación de los avances.',
    'El proyecto es administrativamente factible en su alcance académico, dado que se desarrolló a partir de la documentación interna disponible '
    'y no interviene la operación de la Gerencia de TI. Su adopción posterior depende de la decisión de la organización.')
sub('la norma ISO/IEC 20000-1 (2018)', 'la norma ISO/IEC 20000-1 (ISO/IEC, 2018)')
sub('una solución tecnológica que permitiera automatizar la captura, transformación, almacenamiento y visualización de los indicadores clave de '
    'desempeño (KPI) de los procesos críticos de TI, fortaleciendo así la gestión interna y la toma de decisiones basada en datos.',
    'un modelo de seguimiento del desempeño de los procesos críticos de TI, materializado en un sistema que captura, calcula, evalúa y visualiza sus '
    'indicadores clave de desempeño (KPI) como apoyo a la toma de decisiones basada en datos.')
sub('se realizó en una Administradora de Fondos de Pensiones (AFP) real', 'se basó en el caso de una Administradora de Fondos de Pensiones (AFP) real')
sub('con la meta vigente de cada indicador', 'con la meta definida para cada indicador')
sub('La capa de datos corresponde a la fuente de información del sistema y está compuesta por los archivos CSV generados',
    'Las fuentes de datos del sistema son los archivos CSV o Excel generados')
sub('Finalmente, la capa de visualización corresponde al entorno de usuario',
    'La capa de aplicación, desarrollada en Python con Flask, controla el acceso por perfil y expone los resultados. Finalmente, la capa de '
    'presentación corresponde al entorno de usuario')
sub('de la AFP real donde se implementa el sistema', 'de la AFP real que sirve de caso de estudio')
sub('cumple con los requisitos operativos definidos', 'cumple con los requisitos funcionales definidos')
if not EXP:
    sub('pero no se aplicó, por lo que el objetivo específico 7 se declara parcialmente cumplido.',
        'pero no se aplicó, por lo que el objetivo específico 7 se declara parcialmente cumplido. El levantamiento se realizó durante la '
        'práctica profesional del autor. Terminada la práctica, la empresa continuó con sus actividades y el autor no recibió '
        'retroalimentación sobre el sistema, que corresponde a una primera versión.')
    sub('Al cierre de este informe el instrumento no se ha aplicado, por lo que no se presentan resultados',
        'Al cierre de este informe el instrumento no se ha aplicado: terminada la práctica profesional en que se originó el proyecto, el autor '
        'no recibió retroalimentación de la empresa sobre esta primera versión. Por ello, no se presentan resultados')
    sub('mientras que la validación conceptual por expertos queda pendiente', 'mientras que la conceptual queda pendiente')
sub('La duración total estimada del desarrollo fue de siete meses, contemplando fases de diagnóstico, diseño, implementación y validación.',
    'La duración total estimada del desarrollo fue de siete meses, contemplando fases de diagnóstico, diseño, implementación y validación. '
    'Las Tablas 3 y 4 y las Figuras 5 a 8 muestran la planificación original, de 2025. Proyecto de Título II se retomó en 2026, año en que se '
    'realizaron las pruebas finales y se terminó este informe.')
sub('según los plazos del cronograma (Tablas 3 y 4)', 'según la organización del cronograma (Tablas 3 y 4)')
sub('La planificación estructurada del proyecto (detallada en el cronograma) asegura el cumplimiento de los hitos dentro de los plazos '
    'académicos y organizacionales establecidos.',
    'La planificación del proyecto (detallada en el cronograma) ordenó los hitos del trabajo en las dos etapas académicas.')
sub('Este trabajo diseñó e implementó un modelo', 'En esta memoria se diseñó e implementó un modelo')
sub('el presente trabajo adopta un modelo relacional', 'en este trabajo se adopta un modelo relacional')
sub('Se estima que la elaboración del reporte mensual se reduce de 4,6 horas a unos 8 minutos de carga.',
    'Se estima que el tiempo de elaboración del reporte mensual se reduce de 4,6 horas a aproximadamente 8 minutos de carga de archivos.')
sub('Se estima que la elaboración del reporte mensual pasa de 4,6 horas a unos 8 minutos de carga,',
    'Se estima que el tiempo de elaboración del reporte mensual se reduce de 4,6 horas a aproximadamente 8 minutos de carga de archivos,')
sub('el ahorro de tiempo estimado es de unas 53 horas anuales', 'el ahorro de tiempo estimado es de aproximadamente 53 horas anuales')
sub('estimada en unas 53 horas anuales', 'estimada en aproximadamente 53 horas anuales')
sub('El aporte del trabajo no se limita a la automatización de tareas: el modelo define cómo un catálogo de indicadores institucionales se '
    'convierte en un ciclo de control repetible, que puede extenderse a otros procesos de la Gerencia.',
    'El aporte del trabajo no consiste solo en automatizar tareas, sino también en ordenar la forma de medir los procesos: el modelo establece '
    'qué indicadores se usan, cómo se calculan, qué meta deben cumplir y a quién se avisa cuando hay una desviación. Este mismo procedimiento '
    'puede aplicarse después a otros procesos de la Gerencia.')
sub('disponga de un ciclo repetible de control, análisis y visualización de los indicadores clave de desempeño (KPI)',
    'pueda controlar, analizar y visualizar de forma periódica los indicadores clave de desempeño (KPI)')
sub('El modelo define cómo un catálogo de indicadores institucionales se transforma en un ciclo de control repetible, compuesto por cinco '
    'componentes que se encadenan y retroalimentan:',
    'El modelo organiza la medición del desempeño en un ciclo que se repite en cada período y que tiene cinco componentes:')
sub('¿Cómo puede un modelo de seguimiento del desempeño basado en inteligencia de negocios, materializado en un sistema de visualización de KPI, '
    'contribuir a mejorar la eficiencia en la elaboración de los reportes de indicadores y la gestión del desempeño en una Gerencia de '
    'Tecnologías de la Información?',
    '¿Cómo puede un modelo de seguimiento basado en inteligencia de negocios mejorar la eficiencia en la elaboración de los reportes de '
    'indicadores y apoyar la gestión del desempeño en una Gerencia de Tecnologías de la Información?')
sub('Recopilación de requerimientos mediante entrevistas no estructuradas con el personal de la Gerencia de TI',
    'Recopilación de requerimientos mediante entrevistas no estructuradas con el personal de la Gerencia de TI, conducidas por la jefatura de proyectos')
sub('se realizaron entrevistas no estructuradas con el personal de la Gerencia de TI para validar',
    'se realizaron entrevistas no estructuradas con el personal de la Gerencia de TI, conducidas por la jefatura de proyectos, para validar')
sub('y la interacción con los equipos técnicos de la Gerencia de TI',
    'y el trabajo conjunto del equipo del proyecto, integrado por la jefatura de proyectos, un profesional de ingeniería de procesos y el autor')
if not EXP:
    tf = chk(1285, 'Medición del impacto')
    insert_after(tf, new_par(tf, '<b>Validación con expertos:</b> aplicar el instrumento del Anexo A a un mínimo de tres expertos e incorporar sus '
                                 'observaciones al modelo y al sistema.', bold=False))

# =====================================================================
# PAGINACIÓN: encabezados de tabla, títulos y figuras no quedan separados de su contenido
PRE = ('pStyle',)
def keep_next(p):
    ppr = p.find(q('pPr'))
    if ppr is None:
        ppr = etree.Element(q('pPr')); p.insert(0, ppr)
    if ppr.find(q('keepNext')) is None:
        ppr.insert(1 if ppr.find(q('pStyle')) is not None else 0, etree.Element(q('keepNext')))

def solo_negrita(p):
    rs = [r for r in p.findall(q('r')) if ''.join(t.text or '' for t in r.findall(q('t'))).strip()]
    return bool(rs) and all(r.find(q('rPr')) is not None and r.find(q('rPr')).find(q('b')) is not None
                            and r.find(q('rPr')).find(q('b')).get(q('val')) not in ('0', 'false') for r in rs)

for p in body.findall(q('p')):
    t = txt(p).strip(); nx = p.getnext()
    if cap.match(t):                          # rótulo + título
        keep_next(p)
        if nx is not None and nx.tag == q('p'):
            keep_next(nx)
    elif t and len(t) < 100 and solo_negrita(p):
        keep_next(p)
    if p.find('.//' + q('drawing')) is not None and nx is not None and txt(nx).strip().startswith('Nota.'):
        keep_next(p)
for tb in body.findall(q('tbl')):
    rs = rows(tb)
    prev = tb.getprevious()
    while prev is not None and prev.tag == q('p') and not txt(prev).strip():
        prev = prev.getprevious()
    es_tabla1 = prev is not None and txt(prev).strip() == 'Procesos de la Gerencia de TI'
    sig = tb.getnext()
    con_nota = sig is not None and txt(sig).strip().startswith('Nota.')
    for tr in (rs if tb is t4 else rs[:2] + (rs[-1:] if con_nota else [])):
        for p in tr.iter(q('p')):
            keep_next(p)
    for k, tr in enumerate(rs):
        pr = tr.find(q('trPr'))
        if pr is None:
            pr = etree.Element(q('trPr'))
            pos = 0
            for z, ch in enumerate(tr):
                if ch.tag in (q('tblPrEx'),):
                    pos = z + 1
            tr.insert(pos, pr)
        if pr.find(q('cantSplit')) is None:
            pr.append(etree.Element(q('cantSplit')))
        if k == 0 and not es_tabla1 and pr.find(q('tblHeader')) is None:
            pr.append(etree.Element(q('tblHeader')))

# =====================================================================
# DIAGRAMACIÓN: cada capítulo (Título 2) en página nueva, sin párrafos vacíos de relleno
def es_vacio(p):
    if p.tag != q('p') or txt(p).strip():
        return False
    for t in ('drawing', 'pict', 'object', 'fldChar', 'bookmarkStart'):
        if p.find('.//' + q(t)) is not None:
            return False
    ppr = p.find(q('pPr'))
    if ppr is not None and ppr.find(q('sectPr')) is not None:
        return False
    return True

def limpiar_antes(h):
    prev = h.getprevious()
    while prev is not None and es_vacio(prev):
        nxt = prev.getprevious()
        body.remove(prev)
        prev = nxt
    return prev

titulos = [p for p in body.findall(q('p'))
           if p.find(q('pPr')) is not None and p.find(q('pPr')).find(q('pStyle')) is not None
           and p.find(q('pPr')).find(q('pStyle')).get(q('val')) == 'Ttulo2']
for h in titulos:
    prev = limpiar_antes(h)
    ppr = h.find(q('pPr'))
    if txt(h).strip() == 'RESUMEN':
        continue
    if prev is not None and prev.tag == q('p') and prev.find(q('pPr')) is not None and prev.find(q('pPr')).find(q('sectPr')) is not None:
        continue
    if ppr.find(q('pageBreakBefore')) is None:
        pbb = etree.Element(q('pageBreakBefore'))
        sty = ppr.find(q('pStyle'))
        pos = list(ppr).index(sty) + 1
        for name in ('keepNext', 'keepLines'):
            if ppr.find(q(name)) is not None:
                pos = list(ppr).index(ppr.find(q(name))) + 1
        ppr.insert(pos, pbb)
for p in body.findall(q('p')):
    if txt(p).strip() == 'Validación con expertos':
        limpiar_antes(p)

tree.write(dst, xml_declaration=True, encoding='UTF-8', standalone=True)
print('OK')
