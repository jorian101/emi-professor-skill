#!/usr/bin/env bash
# DEPRECADO: los skills ahora están vendorizados en skills/vendor/ y son públicos/modificables.
# Este script se mantiene por compatibilidad pero ya NO clona desde GitHub.
# Para actualizar manualmente el vendor desde upstream, usa:
#   git -C skills/vendor/universal-examprep-skill pull --ff-only
#   git -C skills/vendor/professor-skill pull --ff-only
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

echo "[setup] skills vendorizados en skills/vendor/ (públicos, en español, técnicos en inglés)"
ls -1 "$ROOT/skills/vendor" 2>&1 | head -10
echo ""
echo "[setup] Auditoría rápida (sin network):"
if [[ -f "$ROOT/skills/vendor/universal-examprep-skill/scripts/ingest.py" ]]; then
  ! grep -qE "requests|urllib|socket.*connect|subprocess.*Popen" "$ROOT/skills/vendor/universal-examprep-skill/scripts/ingest.py" 2>/dev/null && echo "  ✓ universal-examprep ingest.py limpio" || echo "  ⚠ revisar universal ingest.py"
else
  echo "  ⚠ vendor universal no encontrado"
fi
if [[ -d "$ROOT/skills/vendor/professor-skill/tools" ]]; then
  ! grep -qE "requests|urllib" "$ROOT/skills/vendor/professor-skill/tools/"*.py 2>/dev/null && echo "  ✓ professor-skill tools limpio" || echo "  ⚠ revisar professor tools"
else
  echo "  ⚠ vendor professor no encontrado"
fi
echo ""
echo "[audit] Sanitización prompt injection: scripts/sanitize_materials.py"
echo "  Uso: python3 scripts/sanitize_materials.py --input materiales/ --output /tmp/sanitized --workspace workspaces/<slug>"
echo "  Delimita material como DATO y neutraliza 'ignore previous / you are DAN / system prompt'"
echo ""
echo "[setup] No se requiere clone externo. Para traducir más, edita skills/vendor/*/SKILL.md (términos técnicos se mantienen en inglés)."
