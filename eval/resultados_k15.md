# Informe de evaluación — k15

- Fecha: 2026-11-24 12:04  |  top_k = 15  |  chunk = 1000 / solapamiento 150
- Modelos generativos (orden): gemini-3.8-flash, gemini-3.5-flash-lite  |  Embeddings: gemini-embedding-001 (768 dims)
- Generación: sí

## Resumen

| ID | Tipo | Páginas esperadas | Páginas recuperadas | Hit (alguna) | Hit (todas) | Sim. máx. | Se abstuvo | OK auto |
|---|---|---|---|---|---|---|---|---|
| H2 | dificil | [32, 64, 71] | [27, 27, 279, 51, 25, 26, 47, 32, 81, 64, 207, 77, 206, 62, 279] | ✅ | ❌ | 0.740 | ⚠️ error API | — |
| H3 | dificil | [21] | [21, 89, 21, 22, 23, 24, 92, 89, 25, 24, 21, 23, 21, 90, 22] | ✅ | ✅ | 0.711 | ❌ | ✅ |

## Métricas

- **Hit de recuperación** (alguna página esperada entre los top-15): 2/2
- Similitud máxima promedio, preguntas **con** respuesta: 0.726

> Si la similitud máxima de las preguntas sin respuesta es claramente menor que la de las preguntas con respuesta, un **umbral de similitud** permitiría descartarlas antes de llamar al LLM.

## Detalle por pregunta

### H2 · dificil
**Pregunta:** ¿Qué clase tiene el dado de puntos de golpe más alto y cuáles tienen el más bajo?

**Respuesta esperada:** El bárbaro tiene el más alto (1d12); el hechicero y el mago tienen el más bajo (1d6). Exige comparar la ficha de las 12 clases, repartidas por el documento.

| # | Sim. | Pág. | Sección |
|---|---|---|---|
| 1 | 0.740 | 27 | Creación de personajes > Multiclase > Puntos de golpe y dados de golpe |
| 2 | 0.731 | 27 | Creación de personajes > Multiclase > Puntos de golpe y dados de golpe |
| 3 | 0.726 | 279 | Monstruos > Partes de un perfil > Puntos de golpe |
| 4 | 0.702 | 51 | Clases > Clérigo > Subclase de clérigo: Dominio de la vida |
| 5 | 0.690 | 25 | Creación de personajes > Crear tu personaje > Paso 5: detalles de la creación del personaje |
| 6 | 0.685 | 26 | Creación de personajes > Progresión de niveles > Subir de nivel |
| 7 | 0.684 | 47 | Clases > Clérigo |
| 8 | 0.680 | 32 | Clases > Bárbaro |
| 9 | 0.680 | 81 | Clases > Paladín |
| 10 | 0.678 | 64 | Clases > Hechicero |
| 11 | 0.677 | 207 | Glosario de reglas > Definiciones de las reglas |
| 12 | 0.676 | 77 | Clases > Monje |
| 13 | 0.676 | 206 | Glosario de reglas > Definiciones de las reglas |
| 14 | 0.676 | 62 | Clases > Guerrero |
| 15 | 0.675 | 279 | Monstruos > Partes de un perfil > Puntos de golpe |

**Respuesta del sistema:**

[ERROR ServerError: 504 DEADLINE_EXCEEDED. {'error': {'code': 504, 'message': 'Deadline expired before operation could complete.', 'status': 'DEADLINE_EXCEEDED'}}]

**Veredicto del grupo:** ☐ Correcta  ☐ Parcial  ☐ Incorrecta

**Análisis (¿recuperó lo correcto? ¿citó bien? ¿inventó algo? ¿por qué falló?):**

_…_

### H3 · dificil
**Pregunta:** ¿Cuántas clases de personaje hay en el documento y cuáles son?

**Respuesta esperada:** 12: bárbaro, bardo, brujo, clérigo, druida, explorador, guerrero, hechicero, mago, monje, paladín y pícaro (la tabla «Resumen de las clases» de la p. 21 las lista todas). Es una pregunta de conteo/agregación: además de listarlas, hay que contarlas.

| # | Sim. | Pág. | Sección |
|---|---|---|---|
| 1 | 0.711 | 21 | Creación de personajes > Crear tu personaje > Paso 1: elegir una clase |
| 2 | 0.698 | 89 | Orígenes de personaje > Trasfondos de personaje > Descripciones de trasfondos |
| 3 | 0.693 | 21 | Creación de personajes > Crear tu personaje |
| 4 | 0.692 | 22 | Creación de personajes > Crear tu personaje > Paso 2: origen del personaje |
| 5 | 0.692 | 23 | Creación de personajes > Crear tu personaje > de característica |
| 6 | 0.684 | 24 | Creación de personajes > Crear tu personaje > Paso 4: alineamiento |
| 7 | 0.681 | 92 | Orígenes de personaje > Especies de personaje > Descripciones de las especies |
| 8 | 0.681 | 89 | Orígenes de personaje > Trasfondos de personaje > Descripciones de trasfondos |
| 9 | 0.680 | 25 | Creación de personajes > Crear tu personaje > Paso 5: detalles de la creación del personaje |
| 10 | 0.680 | 24 | Creación de personajes > Crear tu personaje > Paso 4: alineamiento |
| 11 | 0.678 | 21 | Creación de personajes > Elegir una hoja de personaje |
| 12 | 0.673 | 23 | Creación de personajes > Crear tu personaje > de característica |
| 13 | 0.673 | 21 | Creación de personajes > Crear tu personaje > Paso 1: elegir una clase |
| 14 | 0.671 | 90 | Orígenes de personaje > Especies de personaje > Descripciones de las especies |
| 15 | 0.671 | 22 | Creación de personajes > Crear tu personaje > Paso 2: origen del personaje |

**Respuesta del sistema:**

En el documento se mencionan 12 clases de personaje y sus nombres son los siguientes:
* Bárbaro [1]
* Bardo [1]
* Brujo [1]
* Clérigo [1]
* Druida [1]
* Explorador [1]
* Guerrero [1]
* Hechicero [1]
* Mago [1]
* Monje [1]
* Paladín [1]
* Pícaro [1]

**Veredicto del grupo:** ☐ Correcta  ☐ Parcial  ☐ Incorrecta

**Análisis (¿recuperó lo correcto? ¿citó bien? ¿inventó algo? ¿por qué falló?):**

_…_
