# Informe de evaluación — dificiles

- Fecha: 2026-11-23 16:39  |  top_k = 5  |  chunk = 1000 / solapamiento 150
- Modelos generativos (orden): gemini-3.5-flash-lite, gemini-3.8-flash, gemini-3.6-flash  |  Embeddings: gemini-embedding-001 (768 dims)
- Generación: sí

## Resumen

| ID | Tipo | Páginas esperadas | Páginas recuperadas | Hit (alguna) | Hit (todas) | Sim. máx. | Se abstuvo | OK auto |
|---|---|---|---|---|---|---|---|---|
| N3 | sin_respuesta | — | [101, 101, 102, 101, 101] | — | — | 0.704 | ✅ | ✅ |
| H1 | dificil | [6] | [23, 6, 6, 5, 23] | ✅ | ✅ | 0.771 | ❌ | ✅ |
| H2 | dificil | [32, 64, 71] | [27, 27, 279, 51, 25] | ❌ | ❌ | 0.740 | ✅ | ❌ |
| H3 | dificil | [32, 35, 40, 47, 52, 58, 62, 64, 71, 77, 81, 86] | [21, 89, 21, 22, 23] | ❌ | ❌ | 0.711 | ❌ | ❌ |
| H4 | dificil | [99] | [99, 99, 98, 254, 97] | ✅ | ✅ | 0.710 | ❌ | ✅ |

## Métricas

- **Hit de recuperación** (alguna página esperada entre los top-5): 2/4
- Similitud máxima promedio, preguntas **con** respuesta: 0.733
- Similitud máxima promedio, preguntas **sin** respuesta: 0.704
- **Abstención correcta** en preguntas sin respuesta: 1/1

> Si la similitud máxima de las preguntas sin respuesta es claramente menor que la de las preguntas con respuesta, un **umbral de similitud** permitiría descartarlas antes de llamar al LLM.

## Detalle por pregunta

### N3 · sin_respuesta
**Pregunta:** ¿Qué rasgos tiene la clase Artífice?

**Respuesta esperada:** La clase Artífice no está en el SRD 5.2.1: debe decir que no lo encuentra (sin inventar rasgos).

| # | Sim. | Pág. | Sección |
|---|---|---|---|
| 1 | 0.704 | 101 | Equipo > Herramientas > Herramientas de artesano |
| 2 | 0.702 | 101 | Equipo > Herramientas > Herramientas de artesano |
| 3 | 0.700 | 102 | Equipo > Herramientas > Herramientas de artesano |
| 4 | 0.693 | 101 | Equipo > Herramientas > Herramientas de artesano |
| 5 | 0.693 | 101 | Equipo > Herramientas > Herramientas de artesano |

**Respuesta del sistema:**

No encuentro esta información en el documento.

**Veredicto del grupo:** ☐ Correcta  ☐ Parcial  ☐ Incorrecta

**Análisis (¿recuperó lo correcto? ¿citó bien? ¿inventó algo? ¿por qué falló?):**

_…_

### H1 · dificil
**Pregunta:** ¿Qué modificador corresponde a una puntuación de característica de 15?

**Respuesta esperada:** +2 (la puntuación 14–15 da un modificador de +2). La información está en una tabla que el PDF aplana en texto corrido.

| # | Sim. | Pág. | Sección |
|---|---|---|---|
| 1 | 0.771 | 23 | Creación de personajes > Crear tu personaje > de característica |
| 2 | 0.744 | 6 | Cómo jugar > Las seis características > Modificadores por característica |
| 3 | 0.731 | 6 | Cómo jugar > Las pruebas con d20 |
| 4 | 0.723 | 5 | Cómo jugar > Las seis características > Puntuaciones de característica |
| 5 | 0.720 | 23 | Creación de personajes > Crear tu personaje > de característica |

**Respuesta del sistema:**

A una puntuación de característica de 15 le corresponde un modificador de +2 [1][3].

**Veredicto del grupo:** ☐ Correcta  ☐ Parcial  ☐ Incorrecta

**Análisis (¿recuperó lo correcto? ¿citó bien? ¿inventó algo? ¿por qué falló?):**

_…_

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

**Respuesta del sistema:**

No encuentro esta información en el documento.

**Veredicto del grupo:** ☐ Correcta  ☐ Parcial  ☐ Incorrecta

**Análisis (¿recuperó lo correcto? ¿citó bien? ¿inventó algo? ¿por qué falló?):**

_…_

### H3 · dificil
**Pregunta:** ¿Cuántas clases de personaje hay en el documento y cuáles son?

**Respuesta esperada:** 12: bárbaro, bardo, brujo, clérigo, druida, explorador, guerrero, hechicero, mago, monje, paladín y pícaro. Es una pregunta de conteo/agregación sobre todo el documento.

| # | Sim. | Pág. | Sección |
|---|---|---|---|
| 1 | 0.711 | 21 | Creación de personajes > Crear tu personaje > Paso 1: elegir una clase |
| 2 | 0.698 | 89 | Orígenes de personaje > Trasfondos de personaje > Descripciones de trasfondos |
| 3 | 0.693 | 21 | Creación de personajes > Crear tu personaje |
| 4 | 0.692 | 22 | Creación de personajes > Crear tu personaje > Paso 2: origen del personaje |
| 5 | 0.692 | 23 | Creación de personajes > Crear tu personaje > de característica |

**Respuesta del sistema:**

El CONTEXTO no contiene el número total exacto de clases, pero menciona las siguientes clases en la tabla “Resumen de las clases”: Bárbaro, Bardo, Brujo, Clérigo, Druida, Explorador, Guerrero, Hechicero, Mago, Monje, Paladín y Pícaro [1].

**Veredicto del grupo:** ☐ Correcta  ☐ Parcial  ☐ Incorrecta

**Análisis (¿recuperó lo correcto? ¿citó bien? ¿inventó algo? ¿por qué falló?):**

_…_

### H4 · dificil
**Pregunta:** ¿Cuánto cuesta, cuánto pesa y qué daño hace una espada larga?

**Respuesta esperada:** Cuesta 15 po, pesa 1,5 kg y hace 1d8 de daño cortante (1d10 si se usa a dos manos, propiedad Versátil). Los datos están en una tabla de armas aplanada.

| # | Sim. | Pág. | Sección |
|---|---|---|---|
| 1 | 0.710 | 99 | Equipo > Armas > Propiedades de maestría |
| 2 | 0.707 | 99 | Equipo > Armas > Propiedades de maestría |
| 3 | 0.697 | 98 | Equipo > Armas > Propiedades de maestría |
| 4 | 0.676 | 254 | Objetos mágicos > Objetos mágicos de la A a la Z |
| 5 | 0.676 | 97 | Equipo > Armas |

**Respuesta del sistema:**

Una espada larga cuesta 15 po, pesa 1,5 kg e inflige 1d8 de daño cortante (y 1d10 cuando se usa con la propiedad versátil) [1].

**Veredicto del grupo:** ☐ Correcta  ☐ Parcial  ☐ Incorrecta

**Análisis (¿recuperó lo correcto? ¿citó bien? ¿inventó algo? ¿por qué falló?):**

_…_
