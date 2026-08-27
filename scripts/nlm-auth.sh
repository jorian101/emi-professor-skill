#!/usr/bin/env bash
# Wrapper sobre nlm-auth-brave — ver /home/jorian/.config/opencode/agents/nlm-auth-instructions.md
# El NOTEBOOKLM_NOTEBOOK_ID se lee de .env.local o del alias local `admin` — nunca hardcodeado en el repo.
set -euo pipefail

SCRIPT="/home/jorian/.local/bin/nlm-auth-brave"

if [[ "${1:-}" == "--check" ]]; then
  echo "[nlm-auth] checking..."
  nlm login --check 2>&1 || true
  echo "---"
  nlm notebook list --quiet 2>&1 | head -20 || true
  # Si tenés alias local configurado, también mostrarlo
  nlm alias list 2>&1 | head -20 || true
  exit 0
fi

if [[ "${1:-}" == "--help" || "${1:-}" == "-h" ]]; then
  echo "Usage: $0 [--check] [--clear] [--force]"
  echo "  --check  solo verifica auth y lista notebooks"
  echo "  --clear  borra perfil Chrome local antes de login (cambiar cuenta)"
  echo "  --force  fuerza overwrite aunque haya credenciales de otra cuenta"
  echo ""
  echo "Configura tu notebook privado en .env.local:"
  echo "  NOTEBOOKLM_NOTEBOOK_ID=<tu-id>"
  echo "  nlm alias set admin \"\$NOTEBOOKLM_NOTEBOOK_ID\""
  exit 0
fi

exec "$SCRIPT" "$@"
