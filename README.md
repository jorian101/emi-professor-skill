# emi-professor-skill

Skill genérico para entender y predecir el estilo de cualquier docente de la EMI. No hardcodea un profesor: extrae su `persona` (muletillas, analogías, forma de preguntar) y genera bancos de preguntas con `provenance` y clasificación por tipo.

> **Privacidad:** este repo solo publica código y plantillas. Audios, PDFs, transcripciones, `persona.md` y IDs/links de notebooks quedan locales (ver `.gitignore` y `.env.example`). Nunca subas nombres de personas ni links privados.

## Qué hace

- Ingesta ordenada: diapositivas → audios → tareas/videos.
- Genera `persona.md` local (muletillas, analogías recurrentes, patrón concepto→anécdota).
- Genera `quiz_bank.json` con `provenance: 🟢 verificado / 🟡 inferido` y `tipo_pregunta: abierta|cerrada|seleccion|analisis|mixta`.
- Vuelca artefactos livianos (wiki, quiz) a NotebookLM vía MCP/CLI para iterar preguntas (config local, no commiteada).

## Quickstart

```bash
# 1. Configurar notebook local (no se commitea)
cp .env.example .env.local
# editar NOTEBOOKLM_NOTEBOOK_ID con tu ID privado

# 2. Auth NotebookLM (Brave + WSL, ver scripts/nlm-auth.sh --help)
./scripts/nlm-auth.sh --check
# si expira:
./scripts/nlm-auth.sh

# 3. Usar el skill dentro de OpenCode
# El agente lee SKILL.md y ejecuta la ingesta en el orden correcto
```

## Estructura

```
SKILL.md                    # skill principal genérico
references/
  persona-template.md
  quiz_bank_template.json
  provenance-guide.md
scripts/
  nlm-auth.sh               # wrapper sobre nlm-auth-brave
```

## Flujo recomendado (ver SKILL.md)

1. Diapositivas primero (esqueleto teórico)
2. Audios → persona + wiki enlazada (🟢)
3. Tareas/videos al final (capa aplicación)
4. Generar quiz_bank usando persona.md como inyección de estilo
5. Volcar a NotebookLM vía alias local (nlm alias set admin <ID>)

## Licencia

MIT
