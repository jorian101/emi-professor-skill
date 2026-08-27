# emi-professor-skill

Skill genérico para entender y predecir el estilo de cualquier docente de la EMI. Extrae `persona` (muletillas, analogías, forma de preguntar), clasifica `tipo_pregunta` y genera banco con `provenance`, sin hardcodear docente. Términos técnicos como `persona.md`, `quiz_bank`, `provenance`, `workspace`, `chapter` se mantienen en inglés.

> **Privacidad:** este repo solo publica código y plantillas en español (técnicos en inglés). Audios, PDFs, transcripciones, `persona.md`, `cuestionario.md/pdf` e IDs/links de notebooks quedan locales en `workspaces/<slug>/` y `.env.local` (ver `.gitignore` y `.env.example`). Nunca subas nombres ni links privados.

## Qué hace

- Ingesta ordenada: **Diapositivas → audios → tareas/videos** (Diapositivas primero define el esqueleto).
- Genera `workspaces/<slug>/persona.md` y `quiz_bank.json` con `provenance: 🟢 verificado / 🟡 inferido` y `tipo_pregunta: abierta|cerrada|seleccion|analisis|mixta`, más `keywords`, `difficulty`, `formato`, `tiempo_estimado`, `knowledge_points` y `trampas`.
- Sanitiza materiales contra prompt injection (`scripts/sanitize_materials.py`): delimita como `DATO` y neutraliza `ignore previous / you are DAN / system prompt`.
- Genera `workspaces/<slug>/cuestionario.md` ordenado por `capitulo` y su `cuestionario.pdf` (reportlab) — ambos en carpeta gitignoreada, uno por tarea es un commit.
- Vuelca a NotebookLM vía `nlm alias admin` (config local) solo al final y explícito.

## Estructura

```
SKILL.md                          # router genérico (español, técnicos en inglés)
skills/
  emi-ingest/      # wrapper universal:exam-ingest (Diapositivas primero, sanitiza)
  emi-persona/     # wrapper professor:Teacher Persona (audios → persona.md)
  emi-quiz/        # wrapper universal:exam-quiz + professor:Course Brain
  vendor/
    universal-examprep-skill/  # vendorizado, traducido a español (técnicos en inglés)
    professor-skill/           # vendorizado, traducido a español
references/
  persona-template.md          # template con señal importancia, rúbrica, formatos, trampas
  quiz_bank_template.json      # schema extendido (keywords, difficulty, formato, etc.)
  provenance-guide.md
scripts/
  nlm-auth.sh                  # wrapper genérico $HOME/.local/bin (sin rutas absolutas)
  sanitize_materials.py        # anti prompt injection
  render_cuestionario_md.py    # md ordenado
  render_cuestionario_pdf.py   # md → pdf (reportlab)
workspaces/<slug>/             # uno por docente, git-ignorado
```

## Quickstart

```bash
# 1. Configurar notebook local (no se commitea)
cp .env.example .env.local
# editar NOTEBOOKLM_NOTEBOOK_ID con tu ID privado
source .env.local && nlm alias set admin "$NOTEBOOKLM_NOTEBOOK_ID"

# 2. Auth NotebookLM (Brave + WSL, sin rutas absolutas)
./scripts/nlm-auth.sh --check || ./scripts/nlm-auth.sh

# 3. Por docente (alias genérico, no nombre real)
SLUG="pacheco-2026-1"
mkdir -p workspaces/$SLUG
./skills/emi-ingest/scripts/run.sh --materials ./materiales --workspace workspaces/$SLUG --lang es
./skills/emi-persona/scripts/run.sh --workspace workspaces/$SLUG --audios ./audios --course "Administración"
./skills/emi-quiz/scripts/run.sh --workspace workspaces/$SLUG
python3 scripts/render_cuestionario_md.py --workspace workspaces/$SLUG
python3 scripts/render_cuestionario_pdf.py --workspace workspaces/$SLUG
# → workspaces/$SLUG/cuestionario.md + cuestionario.pdf (gitignoreados, ordenados por capitulo)
```

## Flujo por tarea (un commit por tarea)

1. `references/persona-template.md` + `quiz_bank_template.json` extendidos (work-unit)
2. `scripts/render_cuestionario_md.py` (md ordenado)
3. `scripts/render_cuestionario_pdf.py` (md → pdf reportlab)
4. Docs y sanitización (este README)

Los cuestionarios generados nunca se commitean (`workspaces/*` + `*.pdf` + `output/` en `.gitignore`). Cada mejora al template o generador sí es un commit.

## Seguridad

- Materiales tratados como `DATO` con delimitadores `<<<MATERIAL_DATA_BEGIN>>>`; se neutralizan `ignore previous`, `you are DAN`, `system prompt`.
- `ingest.py` verificado sin `requests/exec` antes de cada ingesta.
- `.husky/pre-commit` bloquea links privados de NotebookLM, `UUID` y emails en líneas añadidas.

## Licencia

MIT — Skills vendor mantienen MIT original (ver `skills/vendor/*/LICENSE`).
