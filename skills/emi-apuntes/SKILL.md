---
name: emi-apuntes
description: "Genera apuntes ordenados por clase (cronológico) a partir de workspaces/<slug>/persona.md + course.md + quiz_bank.json. Integra tareas sin etiqueta 'tarea', complementa con slides, y explica 'cómo hacer' (visión, misión, objetivo, tarea, métricas, organización)."
version: "0.1.0"
---

# emi-apuntes — Apuntes ordenados por clase (cronológico)

## Objetivo

Generar `workspaces/<slug>/apuntes.md` y `apuntes.pdf` con **orden cronológico por clase (1..N)**, donde cada clase explica a detalle:

- Teoría de slides complementada con matices de audio @ts
- Ejercicios integrados **sin decir "tarea"** (presentados como "ejercicio aplicado")
- "Cómo hacer": visión/misión con verbo al inicio, objetivo verificable (fecha/costo/calidad), métrica vs KPI con cruce población, línea base vs ciclo anterior, organización gerente+sugerente

## Entradas

- `workspaces/<slug>/persona.md` (Teacher Persona: analogías, señales importancia, rúbrica, trampas, formatos)
- `workspaces/<slug>/course.md` (Course Brain: chapter map, peso, tipos, "cómo hacer")
- `workspaces/<slug>/quiz_bank.json` (banco con `clase:1..N`, `fuente @ts`, `knowledge_points`)

## Salida

- `workspaces/<slug>/apuntes.md` (ordenado Clase 1..N, git-ignorado via `workspaces/*`)
- `workspaces/<slug>/apuntes.pdf` (git-ignorado via `workspaces/*` + `*.pdf`)

## Uso

```bash
python3 scripts/render_apuntes_md.py --workspace workspaces/<slug>
python3 scripts/render_apuntes_pdf.py --workspace workspaces/<slug>
```

## Estructura de apuntes por clase

```
## Clase N — Título del Capítulo

### Teoría (slides + audio @ts)
Explicación detallada del tema con matices del audio @ts y slides complementando.

### Cómo hacer: [Tema específico]
Explicación paso a paso de cómo construir/aplicar el concepto.

### Ejercicio aplicado
Ejercicio integrado (sin etiqueta "tarea") que aplica el concepto.

---
```

## Orden

Cronológico por `clase:1..N` inferido por `emi-ingest` (timestamp/nombre audio) y mapeo `chapter -> clase`.

---

## Notas

- Sin dual: los apuntes siempre son orden cronológico único.
- `workspaces/*` + `*.pdf` ya en `.gitignore`.
- Términos técnicos en inglés (`quiz_bank`, `provenance`, `workspace`, `chapter`, `clase`, `persona.md`, `course.md`).