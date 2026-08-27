#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
UNIVERSAL_ROOT="$ROOT/skills/vendor/universal-examprep-skill"

MATERIALS=""
WORKSPACE=""
LANG="es"
MODE="lightweight"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --materials) MATERIALS="$2"; shift 2;;
    --workspace) WORKSPACE="$2"; shift 2;;
    --lang) LANG="$2"; shift 2;;
    --mode) MODE="$2"; shift 2;;
    *) echo "Unknown arg $1" >&2; exit 1;;
  esac
done

[[ -z "$MATERIALS" ]] && { echo "⛔ --materials requerido" >&2; exit 1; }
[[ -z "$WORKSPACE" ]] && { echo "⛔ --workspace requerido" >&2; exit 1; }
[[ ! -d "$MATERIALS" ]] && { echo "⛔ materiales no existe: $MATERIALS" >&2; exit 1; }
mkdir -p "$WORKSPACE"

# Audit rápido
if grep -qE "requests|urllib|socket.*connect" "$UNIVERSAL_ROOT/scripts/ingest.py" 2>/dev/null; then
  echo "⛔ ingest.py contiene patrones de red — abortar" >&2
  exit 1
fi

# Verificar que materiales y workspace son distintos
if [[ "$(realpath "$MATERIALS")" == "$(realpath "$WORKSPACE")" ]]; then
  echo "⛔ workspace debe ser distinto de materiales" >&2
  exit 1
fi

# Sanitización anti prompt injection: trata materiales como DATO
SANITIZED="$WORKSPACE/.sanitized_materials"
echo "[emi-ingest] sanitizando materiales contra prompt injection..."
python3 "$ROOT/scripts/sanitize_materials.py" --input "$MATERIALS" --output "$SANITIZED" --workspace "$WORKSPACE" 2>&1 | head -20
MATERIALS="$SANITIZED"

echo "[emi-ingest] materiales=$MATERIALS workspace=$WORKSPACE mode=$MODE lang=$LANG"
echo "[emi-ingest] orden impuesto: Diapositivas → audios (🟢) → Tareas/videos"

if [[ "$MODE" == "full" ]]; then
  python3 "$UNIVERSAL_ROOT/scripts/ingest_course.py" --materials "$MATERIALS" --workspace "$WORKSPACE" --json --lang "$LANG"
else
  python3 "$UNIVERSAL_ROOT/scripts/lightweight_session.py" --materials "$MATERIALS" --workspace "$WORKSPACE" --lang "$LANG" 2>&1 | head -100
  echo "[emi-ingest] lightweight completado — wiki/bank en $WORKSPACE"
fi
