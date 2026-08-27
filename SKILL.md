---
name: emi-professor-skill
description: "Skill genérico EMI para entender a cualquier docente: extrae su persona (muletillas, analogías, patrón concepto→anécdota) y predice tipo y estilo de preguntas con provenance. Usa NotebookLM vía MCP/CLI. Nunca commitea PII ni material privado."
version: "0.1.0"
---

# EMI Professor Skill — genérico

## Objetivo

Entender a **cualquier docente de la EMI** (no solo uno) y predecir cómo preguntará: tipo (abierta/cerrada/selección/análisis/mixta) + estilo (vocabulario, analogías).

## Principios

- **Genérico:** el core no menciona nombres de docentes ni IDs de notebooks. La especialización entra por `persona.md` y `.env.local` locales.
- **Provenance obligatorio:** toda pregunta lleva `🟢 verificado` (de tus materiales) o `🟡 inferido por IA`. Nunca inventar como confirmado.
- **Privacidad:** `persona.md`, audios, PDFs, transcripciones, IDs y links de notebooks no se commitean (ver `.gitignore`). Sanitizar antes de compartir.
- **Orden de ingesta:** diapositivas → audios → tareas/videos. Tareas al final o contaminan el esqueleto.

## Cuándo usar

- El usuario trae `Diapositivas.pdf`, audios, `Tareas.md`, videos y un notebook de NotebookLM.
- Quiere wiki por capítulos + banco de preguntas con estilo del docente.

## Workflow

### 0) Preflight — Auth NotebookLM

```bash
# Configurar ID local (no commiteado)
cp .env.example .env.local  # NOTEBOOKLM_NOTEBOOK_ID=<tu-id-privado>
source .env.local
./scripts/nlm-auth.sh --check || ./scripts/nlm-auth.sh
nlm alias set admin "$NOTEBOOKLM_NOTEBOOK_ID"
nlm notebook get admin --json
```

Auth usa Brave en Windows vía `nlm-auth-brave` (portproxy 9223→9222, profile `default`).

### 1) Esqueleto teórico (diapositivas primero)

Ingestar `Diapositivas.pdf` para definir capítulos antes de lo oral. Ej: objetivos verificables, pirámide de automatización, procesos, integración de TI.

### 2) Persona del docente (audios)

Generar `persona.md` local a partir de los audios (NO commitear). Capturar:

- muletillas y tics
- analogías recurrentes (ejemplos genéricos: proceso, misión vs visión, etc. — tratar como EJEMPLOS, no como core)
- patrón "concepto formal → anécdota"

Auditoría: los audios son grabaciones informales de estudiantes, con ruido/cortes, para uso personal.

### 3) Enlaces concepto↔audio (provenance 🟢)

Enlazar cada concepto formal con su explicación oral, marcado 🟢. Ej: "línea base" ↔ segunda clase, "alta disponibilidad" ↔ indicadores.

### 4) Capa aplicación (tareas + videos al final)

Cruzar `Tareas.md` + videos con capítulo + audio correspondiente para reconstruir qué se espera entregar aunque la instrucción sea críptica. Ej: "Actividad 2 (Métricas)" → línea base + indicadores.

### 5) Banco de preguntas con estilo

Con `persona.md`, generar `quiz_bank.json` usando vocabulario/analogías reales del docente. Cada ítem:

```json
{
  "id": "q-001",
  "tipo_pregunta": "analisis",
  "enunciado": "...",
  "opciones": null,
  "respuesta": "...",
  "provenance": "🟡",
  "fuente": "indicadores.mp3 @ 12:34",
  "estilo": "analogía de los dos hornos"
}
```

`tipo_pregunta ∈ {abierta, cerrada, seleccion, analisis, mixta}`. Si hay `quiz_bank_template.json` con preguntas reales pasadas, usarlas como 🟢; si no, todo 🟡.

### 6) Volcado a NotebookLM (MCP/CLI) — solo al final

Subir artefactos livianos (texto/JSON/markdown) al notebook existente para iterar ahí (usar alias local, nunca hardcodear ID en repo):

```bash
nlm alias set admin "$NOTEBOOKLM_NOTEBOOK_ID"
nlm source add admin --text "$(cat wiki.md)" --title "wiki EMI — esqueleto + provenance"
nlm source add admin --text "$(cat persona.md)" --title "persona — sanitizada"
# o vía MCP: source_add(source_type="text", text=..., title=..., notebook_id="admin")
nlm source list admin
nlm notebook query admin "¿qué tipo de preguntas hace este docente? dame 5 ejemplos"
```

## Notas de ejecución

- **Derechos:** documentales se transcriben para estudio personal; no subir derivados al repo público.
- **PII:** antes de compartir `persona.md` o wiki, revisar que no queden nombres de compañeros ni comentarios de fondo de los audios.
- **Skills externos auditables:** el plan original menciona `universal-examprep-skill` y `professor-skill` como motores opcionales. Este skill no los requiere; si se instalan, auditar `ingest.py` y permisos de red/exec primero (ver `references/provenance-guide.md`).

## Referencias

- `references/persona-template.md`
- `references/quiz_bank_template.json`
- `references/provenance-guide.md`
