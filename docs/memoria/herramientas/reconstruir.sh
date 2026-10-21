#!/usr/bin/env bash
# Reconstruye la base local con el catálogo institucional.
# Requiere el sustituto de Supabase en ejecución:  python -I supabase_local.py kpi_local.sqlite 54321
set -e
AQUI="$(cd "$(dirname "$0")" && pwd)"
PROYECTO="${1:-C:/Users/felip/OneDrive/Documentos/VS/Proyecto_KPI}"
PLANILLA="${2:-C:/Users/felip/Downloads/KPIs Procesos (1)/KPIs Procesos/KPIs_TI_Procesos_v2.xlsx}"
export SUPABASE_URL=http://127.0.0.1:54321 PYTHONIOENCODING=utf-8

python "$AQUI/sembrar.py" "$PROYECTO" | head -1
cd "$PROYECTO"
python backend/scripts/importar_excel.py "$PLANILLA" 2>/dev/null | grep -E "Resultados|Importación"
python backend/scripts/alinear_catalogo.py 2>/dev/null | grep "alineados"
python backend/scripts/generar_periodos.py 2>/dev/null | grep "Mediciones a generar"
python -I "$AQUI/anonimizar.py" "$AQUI/kpi_local.sqlite"
