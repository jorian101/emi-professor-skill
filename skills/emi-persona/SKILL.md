---
name: emi-persona
description: "Wrapper EMI sobre professor-skill Teacher Persona. Extrae muletillas, analogías, ritmo y patrón concepto→anécdota de audios a workspaces/<slug>/persona.md sanitizada."
version: "0.1.0"
---

# emi-persona — Teacher Persona EMI

## Qué hace

Envuelve `professor-skill` (Teacher Persona) para generar `workspaces/<slug>/persona.md` local, sin commitear.

Captura:

- **Muletillas y tics** (repeticiones, latiguillos)
- **Analogías fijas** (tabla concepto ↔ analogía ↔ fuente `audio @ timestamp`)
- **Ritmo y énfasis** (pausado/anecdótico, dónde insiste)
- **Patrón concepto→anécdota→pregunta**

Usa `tools/professor_writer.py` como scaffold inicial, luego enriquece con extracción de audios.

## Uso

```bash
./skills/emi-persona/scripts/run.sh --workspace workspaces/pacheco-2026-1 --audios ./audios --course "Administración" --alias "Docente A"
# alias evita nombre real — si no se da, usa slug
```

- `--workspace` (requerido): carpeta del docente (git-ignorado).
- `--audios`: carpeta con `.mp3/.m4a/.wav` (informales, con ruido — uso personal).
- `--course`: nombre del curso para `meta.json`.
- `--alias`: alias genérico (default: slug).

## Output

`workspaces/<slug>/persona.md` y `meta.json` con checks:

- `[ ]` Sin nombres de compañeros
- `[ ]` Sin comentarios de fondo
- `[ ]` Sin datos identificables

## Internals

- Llama `python .opencode/skills/professor-skill/tools/professor_writer.py --name <alias> --course <course> --slug <slug> --base-dir workspaces`
- Luego parsea audios (transcripción local) y completa `persona.md` con sección `## Evidencia` (audio @ timestamp, `🟢`).

## Reglas

- Nunca commitear `workspaces/`.
- Si `professor_writer.py` pide `school/department`, usar `EMI` genérico.
