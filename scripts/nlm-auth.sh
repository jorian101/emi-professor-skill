#!/usr/bin/env bash
# Wrapper genérico sobre nlm-auth-brave — ver tu config local de nlm auth
# (ej. $XDG_CONFIG_HOME/opencode/agents/nlm-auth-instructions.md)
# El NOTEBOOKLM_NOTEBOOK_ID se lee de .env.local o del alias local `admin` — nunca hardcodeado en el repo.
set -euo pipefail

# Resolución genérica: variable de entorno > $HOME/.local/bin > PATH
SCRIPT="${NLM_AUTH_BRAVE:-${HOME}/.local/bin/nlm-auth-brave}"
if [[ ! -x "$SCRIPT" ]]; then
  # fallback a PATH
  if command -v nlm-auth-brave >/dev/null 2>&1; then
    SCRIPT="$(command -v nlm-auth-brave)"
  else
    echo "⛔ nlm-auth-brave no encontrado en \$HOME/.local/bin ni en PATH" >&2
    echo "   Instala el helper o define NLM_AUTH_BRAVE=/ruta/a/nlm-auth-brave" >&2
    exit 1
  fi
fi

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
