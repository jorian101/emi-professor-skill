---
name: emi-ingest
description: "Wrapper EMI sobre universal-examprep:exam-ingest. Impone Diapositivas primero como esqueleto, luego audios con provenance, y Tareas/videos al final. Workspace por docente, sin PII en repo."
version: "0.1.0"
---

# emi-ingest — ingesta ordenada EMI

## Qué hace

Envuelve `universal-examprep:exam-ingest` para forzar el orden crítico EMI:

1. **Diapositivas.pdf primero** → define capítulos/wikis antes de lo oral.
2. **Audios** → enlaza concepto ↔ audio con `🟢` (ej. `línea base ↔ segunda clase`).
3. **Tareas.md + videos** → capa aplicación cruzada con capítulo + audio.

Todo en `workspaces/<slug>/` (git-ignorado). Usa `NOTEBOOKLM_NOTEBOOK_ID` solo vía `.env.local`/`alias`.

## Uso

```bash
# materiales: carpeta con Diapositivas.pdf, audios/*.mp3, Tareas.md, videos*
./skills/emi-ingest/scripts/run.sh --materials ./materiales --workspace workspaces/pacheco-2026-1 --lang es
# opciones:
#   --mode full|lightweight  (default: lightweight)
#   --chapter "Alta disponibilidad"  (opcional, para re-ingestar capítulo)
```

`run.sh` resuelve `UNIVERSAL_ROOT=.opencode/skills/universal-examprep-skill` de forma relativa y verifica `scripts/ingest.py` sin `requests/exec` antes de ejecutar.

## Internals

- Si `mode=full`, llama `python scripts/ingest_course.py --materials <m> --workspace <w> --json --lang es`.
- Si `mode=lightweight` (default), llama `python scripts/lightweight_session.py` con límite 8 páginas / 1 batch.
- Siempre verifica `exam_start.py status --materials <m> --workspace <w> --json` con `ready_to_ingest=true` antes.

## Reglas

- `workspaces/<slug>` debe existir y ser distinto de `materiales/`.
- Nunca commitear `workspaces/` ni IDs.
- Si `ingest.py` contiene `requests|urllib|socket.*connect`, abortar y avisar.
