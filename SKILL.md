---
name: emi-professor-skill
description: "Skill genérico EMI para entender a cualquier docente: extrae persona, clasifica tipo de pregunta y genera banco con provenance. Wrappers sobre universal-examprep y professor-skill. Nunca commitea PII."
version: "0.3.0"
---

# EMI Professor Skill — genérico

## Objetivo

Entender a **cualquier docente de la EMI** y predecir cómo preguntará: `tipo_pregunta ∈ {abierta,cerrada,seleccion,analisis,mixta}` + estilo (vocabulario, analogías, ritmo).

## Principios

- **Genérico y portable:** sin nombres de docentes, sin IDs de notebooks, sin rutas absolutas. Todo lo privado va a `.env.local`, `workspaces/<slug>/` y `nlm alias admin` (git-ignorado).
- **Provenance:** `🟢 verificado` vs `🟡 inferido` obligatorio. Nunca presentar IA como oficial.
- **Orden:** Diapositivas → audios → tareas/videos integradas por clase (sin sección "tareas" al final). Slides complementan cada tema.
- **Dual automático:** si no hay exámenes pasados → `pedir cuestionario` genera **dos variantes** (con analogías + teoría pura) del mismo banco; si hay exámenes pasados → single predictivo.

## Estructura

```
workspaces/<slug-docente>/   # git-ignorado, uno por docente
  persona.md                 # Teacher Persona (no commitear)
  course.md                  # Course Brain + chapter map + "cómo hacer"
  quiz_bank.json             # Course Brain + provenance + clase + enunciado_formal
  cuestionario.md / cuestionario-formal.md  # dual si no hay exámenes pasados
  cuestionario.pdf / cuestionario-formal.pdf
  apuntes.md / apuntes.pdf   # orden cronológico por clase, git-ignorado
skills/
  emi-ingest/      # wrapper universal:exam-ingest (Diapositivas primero + sanitiza)
  emi-persona/     # wrapper professor:Teacher Persona (audios → persona.md)
  emi-quiz/        # wrapper universal:exam-quiz + professor:Course Brain
  emi-apuntes/     # apuntes ordenados por clase (cronológico)
  vendor/
    universal-examprep-skill/  # vendorizado, traducido a español (técnicos en inglés)
    professor-skill/           # vendorizado, traducido a español
references/
scripts/
  nlm-auth.sh                  # wrapper genérico $HOME/.local/bin (sin rutas absolutas)
  sanitize_materials.py        # anti prompt injection
  render_cuestionario_md.py    # md ordenado por clase + dual automático
  render_cuestionario_pdf.py   # md → pdf (reportlab)
  render_apuntes_md.py         # apuntes.md ordenado por clase
  render_apuntes_pdf.py        # apuntes.md → pdf (reportlab)
```

## Setup una vez

```bash
cp .env.example .env.local   # NOTEBOOKLM_NOTEBOOK_ID=<tu-id>
./scripts/setup-skills.sh    # verifica vendor auditado (no clona)
./scripts/nlm-auth.sh --check || ./scripts/nlm-auth.sh
source .env.local && nlm alias set admin "$NOTEBOOKLM_NOTEBOOK_ID"
```

`setup-skills.sh` verifica `skills/vendor/` (ya vendorizado) y verifica `ingest.py` sin `requests/exec`.

## Workflow por docente

### 0) Crear workspace

```bash
SLUG="pacheco-2026-1"  # o docente-b-2026-1 — alias, no nombre real si querés
mkdir -p workspaces/$SLUG
```

### 1) emi-ingest — esqueleto teórico (Diapositivas primero + sanitiza)

Ver `skills/emi-ingest/SKILL.md`. Usa `universal:exam-ingest` (`ingest_course.py` / `lightweight_session.py`) pero **impone** Diapositivas como base de capítulos antes de audios. Sanitiza materiales contra prompt injection (`scripts/sanitize_materials.py`). **Asigna `clase:1..N`** por timestamp/nombre audio y cruza tareas/videos a esa clase por `knowledge_points`/`keywords`.

```bash
./skills/emi-ingest/run.sh --materials ./materiales --workspace workspaces/$SLUG --lang es
```

### 2) emi-persona — Teacher Persona (audios)

Ver `skills/emi-persona/SKILL.md`. Usa `professor_writer.py` como scaffold + extracción de muletillas/analogías/ritmo a `workspaces/$SLUG/persona.md`. Genera tabla `analogía → definición formal` para que `--formal` sustituya.

```bash
./skills/emi-persona/run.sh --workspace workspaces/$SLUG --audios ./audios --course "Administración"
```

Sanitiza nombres de fondo antes de escribir. No commitear.

### 3) emi-ingest (2da pasada) — enlaces + capa aplicación

Mismo wrapper, ahora con audios + `Tareas.md`/`videos` enlazados a su `clase` con `🟢` (`línea base ↔ segunda clase`, `alta disponibilidad ↔ indicadores`, etc.).

### 4) emi-quiz — banco predictivo con tipo y estilo

Ver `skills/emi-quiz/SKILL.md`. Mezcla `universal:exam-quiz` (bank-only, no inventa) + `professor:Course Brain` (scope, tipos, grading). Lee `persona.md` + `course.md` + `review_guide.md` para **predecir** preguntas del docente (filtra por estilo, formato, trampas). Cada ítem tiene `enunciado` (con analogías) + `enunciado_formal` (teoría pura) + `clase:1..N`.

```bash
./skills/emi-quiz/run.sh --workspace workspaces/$SLUG
```

### 4) Pedir cuestionario — dual automático si no hay exámenes pasados

```bash
# Verifica exámenes pasados en quiz_bank.json / quiz_bank_template.json (provenance 🟢 + source_type: exam|practice_exam)
# Si NO hay → genera AMBAS variantes (misma cantidad, mismas IDs):
python3 scripts/render_cuestionario_md.py --workspace workspaces/$SLUG --mode dual
# → cuestionario.md (con analogías) + cuestionario-formal.md (teoría pura)

# Si SÍ hay exámenes pasados → single predictivo:
python3 scripts/render_cuestionario_md.py --workspace workspaces/$SLUG --mode con_analogias

# PDF (siempre ambos si dual, o uno si single):
python3 scripts/render_cuestionario_pdf.py --workspace workspaces/$SLUG --both
# → cuestionario.pdf + cuestionario-formal.pdf (dual) / cuestionario.pdf (single)
```

Ambos markdown/PDF ordenados por **Clase 1..N** (cronológico), con tabla `Clase | Capítulo | # | Tipos` y detalle por pregunta con `tipo`, `estilo/formal`, `formato/tiempo`, `provenance`, `keywords`, `trampa`, `rúbrica`.

### 5) Pedir apuntes ordenados por tema

```bash
python3 scripts/render_apuntes_md.py --workspace workspaces/$SLUG
# → workspaces/$SLUG/apuntes.md (git-ignorado)

python3 scripts/render_apuntes_pdf.py --workspace workspaces/$SLUG
# → workspaces/$SLUG/apuntes.pdf (git-ignorado)
```

**Estructura de apuntes (Clase 1..N cronológico):**

- `## Clase N — Título` — Resumen preguntas + tipos
- `## Temas principales` + `## Conceptos clave` (de quiz_bank + course.md)
- `## Cómo hacer` — explicación paso a paso:
  - Clase 1: Proceso genérico (entradas→proceso→salidas 60-75g), PHVA, auditoría checklist
  - Clase 2: Visión/Misión (verbo al inicio), objetivo verificable (12% ROI 31/dic + fecha/costo/calidad), pirámide automatización
  - Clase 3: Métrica vs KPI (cruce población), línea base (ciclo anterior), caso marraqueta 33% / COVID
  - Clase 4: Delegación (autoridad sí, responsabilidad no), Casón/Vito Rico, firma no es autógrafo, gerente+sugerente, documentación paralela
  - Clase 5: Casos aplicados (Finca La Florita cadena lácteos, Wawa Laptop, Apple lujo esencial, IA fútbol)
  - Clase 6: Seguridad interna (CCleaner ATC, robo≠hurto token, DHCP rogue CID), Tier IV (28 min/año 99.995%, 2N, 96h)
- `## Ejercicios aplicados` (sin etiqueta "tarea", presentados como ejercicio aplicado)
- `## Analogías y señales` (de `persona.md`: marraqueta=proceso, Gargamel/SpaceX=Misión/Visión, 2 hornos=2N, etc.)

### 5) Volcado a NotebookLM — solo al final y explícito

```bash
nlm alias set admin "$NOTEBOOKLM_NOTEBOOK_ID"
nlm source add admin --text "$(cat workspaces/$SLUG/wiki.md)" --title "wiki — $SLUG"
nlm source add admin --text "$(cat workspaces/$SLUG/persona.md)" --title "persona sanitizada — $SLUG"
nlm notebook query admin "¿qué tipo de preguntas hace este docente? dame 5 ejemplos por tipo"
```

## Notas

- **Derechos:** documentales solo para estudio personal.
- **PII:** revisar `persona.md` antes de compartir.
- **Audit:** todo wrapper verifica `ingest.py` sin red/exec (ver `references/provenance-guide.md`).
- **Dual automático:** `has_past_exams = true` si `quiz_bank_template.json` o `quiz_bank.json` tiene `provenance 🟢` con `source_type: exam|practice_exam` de ese docente. Si `false` → dual; si `true` → single predictivo.
- **Orden cronológico:** `emi-ingest` infiere `clase:1..N` por timestamp/nombre audio (`adm primera clase → Clase1`, `vision → Clase2`…) y cruza `Tareas/videos` a esa `clase` por `knowledge_points`/`keywords` (no sección "tareas" al final). `apuntes.md` y `cuestionario.md` usan `clase` para orden cronológico `Clase 1..N`.

## Referencias

- `skills/emi-ingest/SKILL.md`, `skills/emi-persona/SKILL.md`, `skills/emi-quiz/SKILL.md`, `skills/emi-apuntes/SKILL.md`
- `references/persona-template.md`, `quiz_bank_template.json`, `provenance-guide.md`