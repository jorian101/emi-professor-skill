---
name: universal-exam-cram-coach
description: "Coach estructurado para repaso intensivo antes del examen: parsea materiales, genera wiki por capítulos y quiz_bank con provenance, organiza práctica por tipo y registra progreso. Usa términos técnicos en inglés (quiz_bank, provenance, workspace, chapter) aunque la explicación esté en español."
license: MIT
metadata:
  version: "4.3"
  author: ZeKaiNie
---

# Universal Exam Cram Coach — Router

Este router neutral despacha el repaso intensivo al control por capítulos (wiki + bank) y a sus wording packs; no es un manual duplicado.

## Dispatch de idioma

Lee `study_state.json.language` y carga el pack correspondiente ANTES de emitir salida visible:

- `zh` → `locales/zh/SKILL.md` + pack zh del sub-skill
- `en` → `locales/en/SKILL.md` + pack en
- `bilingual` → bloque zh + `> EN:` mirror (ver `docs/language-policy.md`)

`中文`, `English`, `双语` siguen siendo alias válidos. En el primer contacto se elige modo, budget e idioma, y se muestra la opción de procesamiento `lightweight (recomendado) / full`; `exam_start.py confirm` persiste la elección con receipt. Por defecto `lightweight`; solo `full` explícito abre ingesta completa. Más tarde `update_progress.py set --language` aplica al siguiente turno. Por defecto español/inglés según apertura; bilingüe solo explícito.

## Capa de control (comportamiento)

El comportamiento vive en `skills/exam-cram/SKILL.md` y sub-skills:

| Sub-skill | Rol |
|---|---|
| `exam-ingest` | Construir/validar workspace |
| `exam-tutor` | Enseñanza perezosa por capítulo |
| `exam-study-guide` | Guía tipada y gate de artefactos visuales |
| `exam-quiz` | Selección/grading solo desde bank |
| `exam-review` | Replay de errores/confusiones |
| `exam-cheatsheet` | Handout final |
| `exam-audit` | Health check solo lectura |
| `exam-help` | Referencia rápida |
| `confusion-tracker` | Tracking de confusiones |

Fallback genérico: `AGENTS.md`.

## Instalación y esenciales

- En `scripts/`, usa `exam_start.py status`, luego `exam_start.py confirm --course <name> --materials <dir> --workspace <ws> --mode <mode> --time-budget <tier> --language <lang> --processing-mode <lightweight|full>`. Escribe confirmación/state/receipt. Por defecto `lightweight_session.py` procesa solo páginas del phase actual (máx 8 páginas). `ingest_course.py` es la ruta `full` con receipts, validación y `provenance` `🟢/🟡/⚠️`.
- Contrato de archivos del workspace (wiki / quiz bank / state / assets): `docs/file-format.md`.
- Política de idioma: `docs/language-policy.md`.
- Carga por host: `docs/agent-portability.md`.
- Capacidades PDF por host: `docs/pdf-capability-adapters.md`.
- `processing_mode` y `artifact_mode` son independientes. `lightweight` nunca genera Study Guide; `visual` explícito invoca `exam-study-guide`. MinerU/Docling/LangGraph solo si se piden explícitamente y son remotos.

> Nota de traducción: este SKILL.md está en español para el proyecto EMI; términos técnicos como `workspace`, `quiz_bank`, `provenance`, `chapter`, `ingest` se mantienen en inglés para compatibilidad con scripts.
