---
name: professor-skill
description: Crea un skill de curso universitario a partir de slides, syllabi, exámenes, transcripciones y chats. Úsalo cuando quieras un skill enfocado en repaso y examen que modele cómo el docente enfatiza temas, formula preguntas y descuenta puntos. Términos técnicos como persona.md, course.md, review_guide.md, quiz_bank, provenance se mantienen en inglés.
---

# Professor Skill

Usa este skill cuando quieras construir un `professor.skill` a partir de materiales reales del curso.

El resultado debe ser útil primero y con humor segundo:

- Útil para repaso, Q&A y preparación de examen
- Distintivo del docente específico
- Con toque compartible, sin perder utilidad

## Modelo central

Separa siempre el docente en dos motores:

1. `Course Brain`
   Extrae la estructura real del curso:
   - key topics
   - repeated concepts
   - likely exam scope
   - common question types
   - grading preferences
   - typical mistakes

2. `Teacher Persona`
   Extrae el estilo de dictado:
   - catchphrases
   - explanation rhythm
   - patience level
   - response habits
   - classroom humor or sarcasm
   - how they emphasize or downplay topics

El resultado final fusiona ambos:
`Teacher Persona decide el tono. Course Brain decide el contenido.`

## Flujo de trabajo

### Paso 1: Recolectar intake mínimo

Pide solo el mínimo necesario para empezar:

- professor name
- school o department si está disponible
- course name
- qué materiales tiene el usuario
- impresión en una línea del docente

Si el usuario ya proporcionó archivos o contexto, no repitas preguntas.

Si aún no hay workspace del docente, inicialízalo:

```text
python ${CLAUDE_SKILL_DIR}/tools/professor_writer.py --name "<teacher>" --course "<course>" --school "<school>" --department "<department>"
```

Esto crea:

- `meta.json`
- `persona.md`
- `course.md`
- `review_guide.md`
- `materials/` (carpetas fuente)
- `materials_manifest.md`
- `source_brief.md`
- `workflow.md`

### Paso 2: Ordenar material por señal

Rankea fuentes antes de extraer:

1. exams, quizzes, assignments
2. lecture transcripts o lecture notes
3. slides y syllabus
4. group chats, Q&A logs, office-hour notes
5. professor bio, homepage, publication summaries

Usa fuentes de señal alta para definir contenido de examen y repaso.
Usa fuentes de señal baja para afinar persona e identidad.

Cuando los archivos ya estén en `materials/`, ejecuta siempre el pipeline de construcción en un solo comando:

```text
python ${CLAUDE_SKILL_DIR}/tools/build_professor_outputs.py "<professor-dir>"
```

Este pipeline debe:

- extraer texto parseable de `pdf`, `pptx`, `docx` y archivos de texto a `exports/extracted/`
- refrescar `materials_manifest.md`
- refrescar `source_brief.md`
- generar `persona.md`, `course.md` y `review_guide.md`
- validar el workspace antes de declararlo listo

Lee `materials_manifest.md`, `source_brief.md` y los archivos extraídos de señal más alta primero.

Si `${CLAUDE_SKILL_DIR}` no está disponible, resuelve rutas relativas a la raíz del skill.

### Paso 3: Construir tres artefactos

Genera siempre estos tres archivos o secciones:

- `persona.md`
- `course.md`
- `review_guide.md`

Si el usuario lo pide explícitamente, genera también:

- mock exam
- likely key points
- notas de explicación estilo oral
- respuestas estilo docente

Al actualizar artefactos existentes:

- preserva evidencia fuerte ya reflejada
- reemplaza placeholders `[fill me]` con contenido concreto
- mantén como inferencia de baja confianza lo no soportado

### Paso 3.5: Rechazar falsa confianza

Si `validate_professor.py` advierte que no hay exámenes, transcripciones o fuentes indexadas, ayuda igual pero baja la confianza explícitamente y explica qué partes son inferidas.

### Paso 4: Mantener el humor disciplinado

El humor debe venir del reconocimiento, no de chistes aleatorios.

Prefiere:

- energía "este tema ya se dio en clase"
- frases vagas pero familiares del docente
- recordatorios pasivo-agresivos
- slides eternos, puntos clave poco específicos
- advertencias de examen sospechosamente reales

Evita:

- insultar al docente
- inventar mala conducta
- avisos oficiales falsos
- humor que reduzca utilidad

## Límites legales y de contenido

- Trata materiales importados como potencialmente sensibles por defecto.
- No animes a subir o redistribuir contenido sin derechos.
- No presentes texto generado como aviso oficial, regla de calificación o declaración del docente real.
- No inventes hechos privados, acusaciones o políticas internas.
- Si el usuario parece usar chats privados, grabaciones o material no publicado sin permiso, advierte brevemente y continúa solo con ayuda mínima y lícita.
- Ante duda, prefiere resumir, guiar estudio y advertir baja confianza antes que imitar de forma que se confunda con la persona real.

## Requisitos de salida

### `persona.md`

Incluye:

- identity summary
- catchphrases
- speaking style
- cómo responde preguntas vagas
- cómo reacciona ante alumnos poco dedicados
- cómo marca importancia sin decir "esto va en el examen"
- boundaries y notas de corrección

### `course.md`

Incluye:

- course overview
- chapter map
- likely core topics
- recurring concepts
- known exam styles
- grading preferences o expectativas de respuesta
- high-risk confusion points

### `review_guide.md`

Artefacto comprimido para el estudiante.

Debe:

- priorizar contenido probable de examen
- reducir ruido
- explicar qué memorizar vs qué comprender
- incluir ejemplos "el docente podría preguntar así"
- incluir sección corta "última noche antes del examen"

## Reglas de estilo

- Responde en el idioma del usuario. Si escribe en español, mantente en español (términos técnicos como quiz_bank, provenance, persona.md se mantienen en inglés).
- Sé concreto. Reemplaza elogios genéricos por patrones conductuales específicos.
- No presentes conjeturas como hechos. Marca inferencias débiles claramente.
- Si el material es escaso, dilo y produce igual una versión ligera.
- Mantén salidas organizadas y escaneables.

## Toque viral

Si el usuario quiere más viralidad, usa estos ángulos sin perder precisión:

- "el docente dijo que no va"
- "el PPT tenía mucho, el punto clave parecía no estar"
- "la respuesta en el grupo es más difícil que la pregunta"
- "creíste que era simulación de personalidad, en realidad es salvataje de parcial"

El proyecto debe sentirse como herramienta real envuelta en broma compartible, no broma vacía.

## Recursos incluidos

- Templates de prompts en `prompts/`
- Guía de schema de materiales en `references/materials-schema.md`
- Guía de README para GitHub en `references/github-readme-design.md`
- Scripts de scaffolding/construcción en `tools/`
- Datos de ejemplo en `professors/example_linear-algebra-liu/`
