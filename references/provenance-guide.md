# Provenance — 🟢 vs 🟡

- **🟢 verificado:** viene directo de tus materiales (diapositivas, audio con timestamp, tarea). Citable.
- **🟡 inferido por IA:** supuesto del modelo a partir del estilo del docente. Útil para practicar, NO es pregunta confirmada.

## Reglas

1. Si tenés `quiz_bank_template.json` con preguntas reales pasadas, márcalas 🟢 y cita fuente.
2. Sin preguntas reales, todo lo generado es 🟡.
3. Nunca presentes 🟡 como oficial del docente.
4. En wiki, cada afirmación enlaza a fuente con timestamp o página.

## Auditoría de skills externos

Si usás `universal-examprep-skill` o `professor-skill`:

- Revisar `ingest.py` línea por línea (sin `requests`, `exec`, `subprocess` inesperado).
- Verificar permisos de red del skill antes de dar audios.
- Mantener `persona.md` local; no dejar que un skill lo suba.
