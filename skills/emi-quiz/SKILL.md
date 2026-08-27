---
name: emi-quiz
description: "Wrapper EMI sobre universal:exam-quiz + professor:Course Brain. Genera quiz_bank.json con tipo_pregunta y provenance en workspaces/<slug>/."
version: "0.1.0"
---

# emi-quiz — banco con tipo y estilo EMI

## Qué hace

Mezcla:

- **universal:exam-quiz** — bank-only, no inventa, grading por `keywords`.
- **professor:Course Brain** — scope, tipos frecuentes, grading preferences, mistakes.

Salida: `workspaces/<slug>/quiz_bank.json` con `tipo_pregunta` + `provenance` + `estilo`.

## Schema por ítem

```json
{
  "id": "q-001",
  "tipo_pregunta": "analisis",
  "enunciado": "...",
  "opciones": ["A) ...", "B) ..."] ,
  "respuesta": "B",
  "provenance": "🟢",
  "fuente": "indicadores.mp3 @ 12:34 + Diapositivas.pdf p.8",
  "estilo": "analogía dos hornos",
  "capitulo": "Alta disponibilidad",
  "chapter": "ch02"
}
```

`tipo_pregunta ∈ {abierta,cerrada,seleccion,analisis,mixta}`. `provenance` `🟢` solo si fuente está en materiales; si no, `🟡`.

## Uso

```bash
./skills/emi-quiz/scripts/run.sh --workspace workspaces/pacheco-2026-1
# lee workspaces/<slug>/persona.md + wiki/ + references/quiz_bank_template.json
# escribe workspaces/<slug>/quiz_bank.json
```

Si `references/quiz_bank_template.json` contiene preguntas reales pasadas, se importan como `🟢`.

## Internals

- Filtra por `chapter`/`phase` disponible en `quiz_bank.json` de `universal`.
- Para `answer_context`/`figure`, exige render via `show_question_assets.py` (fail-closed).
- Persiste `study_state.json` si falta (`update_progress.py init`).

## Reglas

- Nunca presentar `🟡` como oficial.
- Cada ítem termina con `Fuente: <file/page> | Respuesta: <material/AI> | 🟢/🟡/⚠️`.
