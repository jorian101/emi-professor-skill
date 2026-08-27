#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"

WORKSPACE=""
TEMPLATE="$ROOT/references/quiz_bank_template.json"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --workspace) WORKSPACE="$2"; shift 2;;
    --template) TEMPLATE="$2"; shift 2;;
    *) echo "Unknown arg $1" >&2; exit 1;;
  esac
done

[[ -z "$WORKSPACE" ]] && { echo "⛔ --workspace requerido" >&2; exit 1; }
mkdir -p "$WORKSPACE"

PERSONA="$WORKSPACE/persona.md"
[[ -f "$PERSONA" ]] || echo "⚠️  $PERSONA no existe — genera primero emi-persona" >&2

UNIVERSAL_BANK="$WORKSPACE/references/quiz_bank.json"
if [[ -f "$UNIVERSAL_BANK" ]]; then
  echo "[emi-quiz] usando bank de universal: $UNIVERSAL_BANK"
  cp "$UNIVERSAL_BANK" "$WORKSPACE/quiz_bank.json"
elif [[ -f "$TEMPLATE" ]]; then
  echo "[emi-quiz] creando desde $TEMPLATE"
  cp "$TEMPLATE" "$WORKSPACE/quiz_bank.json"
else
  echo "[]" > "$WORKSPACE/quiz_bank.json"
fi

python3 - <<'PY' "$WORKSPACE/quiz_bank.json"
import json, sys
path = sys.argv[1]
data = json.load(open(path))
for item in data:
    assert "tipo_pregunta" in item, f"falta tipo_pregunta en {item.get('id')}"
    assert item["tipo_pregunta"] in {"abierta","cerrada","seleccion","analisis","mixta"}, item
    assert "provenance" in item
print(f"[emi-quiz] validado {len(data)} items en {path}")
PY

echo "[emi-quiz] listo: $WORKSPACE/quiz_bank.json — revisar provenance 🟢/🟡"
