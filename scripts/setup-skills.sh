#!/usr/bin/env bash
# Instala localmente los skills auditados (no se commitean, se clonan bajo .opencode/skills/)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SKILLS_DIR="$ROOT/.opencode/skills"
mkdir -p "$SKILLS_DIR"

clone_or_update() {
  local url=$1
  local dest=$2
  if [[ -d "$dest/.git" ]]; then
    echo "[setup] actualizando $dest..."
    git -C "$dest" pull --ff-only 2>&1 | tail -3
  else
    echo "[setup] clonando $url -> $dest..."
    git clone --depth 1 "$url" "$dest" 2>&1 | tail -3
  fi
}

clone_or_update "https://github.com/ZeKaiNie/universal-examprep-skill.git" "$SKILLS_DIR/universal-examprep-skill"
clone_or_update "https://github.com/CommitHu502Craft/professor-skill.git" "$SKILLS_DIR/professor-skill"

echo "[setup] skills listos en $SKILLS_DIR"
ls -1 "$SKILLS_DIR"
echo "[setup] Auditoría rápida: ingest.py sin network/exec"
! grep -qE "requests|urllib|socket.*connect|subprocess.*Popen" "$SKILLS_DIR/universal-examprep-skill/scripts/ingest.py" 2>/dev/null && echo "  ✓ universal-examprep ingest.py limpio" || echo "  ⚠ revisar universal ingest.py"
! grep -qE "requests|urllib" "$SKILLS_DIR/professor-skill/tools/"*.py 2>/dev/null && echo "  ✓ professor-skill tools limpio (solo smoke_test usa subprocess local)" || echo "  ⚠ revisar professor tools"
