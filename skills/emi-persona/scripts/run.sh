#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
PROF_ROOT="$ROOT/.opencode/skills/professor-skill"

WORKSPACE=""
AUDIOS=""
COURSE="Curso EMI"
ALIAS=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --workspace) WORKSPACE="$2"; shift 2;;
    --audios) AUDIOS="$2"; shift 2;;
    --course) COURSE="$2"; shift 2;;
    --alias) ALIAS="$2"; shift 2;;
    *) echo "Unknown arg $1" >&2; exit 1;;
  esac
done

[[ -z "$WORKSPACE" ]] && { echo "⛔ --workspace requerido" >&2; exit 1; }
mkdir -p "$WORKSPACE"
SLUG="$(basename "$WORKSPACE")"
ALIAS="${ALIAS:-$SLUG}"

# Scaffold via professor_writer.py (base-dir = workspaces)
python3 "$PROF_ROOT/tools/professor_writer.py" --name "$ALIAS" --course "$COURSE" --slug "$SLUG" --base-dir "$ROOT/workspaces" 2>&1 | head -20 || true

# Back-compat: professor_writer crea workspaces/$SLUG/persona.md, si WORKSPACE es workspaces/$SLUG ya está; si es subpath, asegurar
if [[ ! -f "$WORKSPACE/persona.md" && -f "$ROOT/workspaces/$SLUG/persona.md" ]]; then
  # ya creado en lugar correcto
  :
fi

# Si hay audios, anexar evidencia
if [[ -n "$AUDIOS" && -d "$AUDIOS" ]]; then
  echo "[emi-persona] audios $AUDIOS -> $WORKSPACE/persona.md"
  if ! grep -q "## Evidencia" "$WORKSPACE/persona.md" 2>/dev/null; then
    cat >> "$WORKSPACE/persona.md" <<EOF

## Evidencia (audios)

| Audio | Estado |
|---|---|
EOF
    shopt -s nullglob
    for f in "$AUDIOS"/*.mp3 "$AUDIOS"/*.m4a "$AUDIOS"/*.wav; do
      [[ -f "$f" ]] || continue
      echo "| $(basename "$f") | pendiente transcripción |" >> "$WORKSPACE/persona.md"
    done
    shopt -u nullglob
  fi
fi

if ! grep -q "Notas de sanitización" "$WORKSPACE/persona.md" 2>/dev/null; then
  cat >> "$WORKSPACE/persona.md" <<'EOF'

## Notas de sanitización
- [ ] Sin nombres de compañeros
- [ ] Sin comentarios de fondo
- [ ] Sin datos identificables
EOF
fi

echo "[emi-persona] listo: $WORKSPACE/persona.md"
