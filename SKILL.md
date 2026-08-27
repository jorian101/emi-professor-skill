---
name: emi-professor-skill
description: "Skill genérico EMI para entender a cualquier docente: extrae persona, clasifica tipo de pregunta y genera banco con provenance. Wrappers sobre universal-examprep y professor-skill. Nunca commitea PII."
version: "0.2.0"
---

# EMI Professor Skill — genérico

## Objetivo

Entender a **cualquier docente de la EMI** y predecir cómo preguntará: `tipo_pregunta ∈ {abierta,cerrada,seleccion,analisis,mixta}` + estilo (vocabulario, analogías, ritmo).

## Principios

- **Genérico y portable:** sin nombres de docentes, sin IDs de notebooks, sin rutas absolutas. Todo lo privado va a `.env.local`, `workspaces/<slug>/` y `nlm alias admin` (git-ignorado).
- **Provenance:** `🟢 verificado` vs `🟡 inferido` obligatorio. Nunca presentar IA como oficial.
- **Orden:** Diapositivas → audios → tareas/videos. Tareas al final.

## Estructura

```
workspaces/<slug-docente>/   # git-ignorado, uno por docente
  persona.md                 # Teacher Persona (no commitear)
  wiki/ quiz_bank.json       # Course Brain + provenance
skills/
  emi-ingest/   # wrapper universal:exam-ingest
  emi-persona/  # wrapper professor:Teacher Persona
  emi-quiz/     # wrapper universal:exam-quiz + professor:Course Brain
references/
scripts/nlm-auth.sh / setup-skills.sh
```

## Setup una vez

```bash
cp .env.example .env.local   # NOTEBOOKLM_NOTEBOOK_ID=<tu-id>
./scripts/setup-skills.sh    # clona/actualiza wrappers auditados en .opencode/skills/
./scripts/nlm-auth.sh --check || ./scripts/nlm-auth.sh
source .env.local && nlm alias set admin "$NOTEBOOKLM_NOTEBOOK_ID"
```

`setup-skills.sh` clona `universal-examprep-skill` y `professor-skill` en `.opencode/skills/` (git-ignorado) y verifica `ingest.py` sin `requests/exec`.

## Workflow por docente

### 0) Crear workspace

```bash
SLUG="pacheco-2026-1"  # o docente-b-2026-1 — alias, no nombre real si querés
mkdir -p workspaces/$SLUG
```

### 1) emi-ingest — esqueleto teórico (Diapositivas primero)

Ver `skills/emi-ingest/SKILL.md`. Usa `universal:exam-ingest` (`ingest_course.py` / `lightweight_session.py`) pero **impone** Diapositivas como base de capítulos antes de audios.

```bash
./skills/emi-ingest/run.sh --materials ./materiales --workspace workspaces/$SLUG --lang es
```

### 2) emi-persona — Teacher Persona (audios)

Ver `skills/emi-persona/SKILL.md`. Usa `professor_writer.py` como scaffold + extracción de muletillas/analogías/ritmo a `workspaces/$SLUG/persona.md`.

```bash
./skills/emi-persona/run.sh --workspace workspaces/$SLUG --audios ./audios
```

Sanitiza nombres de fondo antes de escribir. No commitear.

### 3) emi-ingest (2da pasada) — enlaces + capa aplicación

Mismo wrapper, ahora con audios + `Tareas.md`/`videos` enlazados a capítulos con `🟢` (`línea base ↔ segunda clase`, `alta disponibilidad ↔ indicadores`, etc.).

### 4) emi-quiz — banco con tipo y estilo

Ver `skills/emi-quiz/SKILL.md`. Mezcla `universal:exam-quiz` (bank-only, no inventa) + `professor:Course Brain` (scope, tipos, grading). Cada ítem:

```json
{"id":"q-001","tipo_pregunta":"analisis","enunciado":"...","opciones":null,"respuesta":"...","provenance":"🟡","fuente":"indicadores.mp3 @ 12:34","estilo":"analogía dos hornos","capitulo":"Alta disponibilidad"}
```

Si `references/quiz_bank_template.json` tiene preguntas reales, entran como `🟢`.

```bash
./skills/emi-quiz/run.sh --workspace workspaces/$SLUG
```

### 5) Cuestionario — markdown ordenado + PDF

```bash
# Markdown ordenado por capítulo (resumen + detalle con tipo, estilo, formato/tiempo, keywords, trampa, rúbrica)
python3 scripts/render_cuestionario_md.py --workspace workspaces/$SLUG
# → workspaces/$SLUG/cuestionario.md (git-ignorado)

# PDF desde ese markdown (reportlab, en misma carpeta gitignoreada)
python3 scripts/render_cuestionario_pdf.py --workspace workspaces/$SLUG
# → workspaces/$SLUG/cuestionario.pdf (git-ignorado via workspaces/* + *.pdf)
```

Por tarea es un commit: cada generación por tarea/capítulo se commitea como work-unit si se desea versionar el template; los cuestionarios generados nunca se commitean.

### 6) Volcado a NotebookLM — solo al final y explícito

```bash
nlm alias set admin "$NOTEBOOKLM_NOTEBOOK_ID"
nlm source add admin --text "$(cat workspaces/$SLUG/wiki.md)" --title "wiki — $SLUG"
nlm source add admin --text "$(cat workspaces/$SLUG/persona.md)" --title "persona sanitizada — $SLUG"
nlm notebook query admin "¿qué tipo de preguntas hace este docente? dame 5 ejemplos por tipo"
```

## Notas

- Derechos: documentales solo para estudio personal.
- PII: revisar `persona.md` antes de compartir.
- Audit: todo wrapper verifica `ingest.py` sin red/exec (ver `references/provenance-guide.md`).

## Referencias

- `skills/emi-ingest/SKILL.md`, `skills/emi-persona/SKILL.md`, `skills/emi-quiz/SKILL.md`
- `references/persona-template.md`, `quiz_bank_template.json`, `provenance-guide.md`
