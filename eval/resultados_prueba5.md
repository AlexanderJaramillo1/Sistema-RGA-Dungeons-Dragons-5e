# Informe de evaluación — prueba5

- Fecha: 2026-11-29 16:37  |  top_k = 5  |  chunk = 1000 / solapamiento 150
- Modelos generativos (orden): gemini-3.8-flash, gemini-3.5-flash-lite  |  Embeddings: gemini-embedding-001 (768 dims)
- Generación: sí

## Resumen

| ID | Tipo | Páginas esperadas | Páginas recuperadas | Hit (alguna) | Hit (todas) | Sim. máx. | Se abstuvo | OK auto |
|---|---|---|---|---|---|---|---|---|
| D1 | directa | [8] | [8, 8, 200, 6, 210] | ✅ | ✅ | 0.823 | ❌ | ✅ |
| D3 | directa | [18] | [18, 198, 8, 18, 19] | ✅ | ✅ | 0.756 | ❌ | ✅ |
| M3 | combinar_fragmentos | [198] | [198, 18, 117, 131, 126] | ✅ | ✅ | 0.744 | ❌ | ✅ |
| N1 | sin_respuesta | — | [287, 288, 322, 283, 348] | — | — | 0.684 | ✅ | ✅ |
| N3 | sin_respuesta | — | [101, 101, 102, 101, 101] | — | — | 0.704 | ✅ | ✅ |

## Métricas

- **Hit de recuperación** (alguna página esperada entre los top-5): 3/3
- Similitud máxima promedio, preguntas **con** respuesta: 0.775
- Similitud máxima promedio, preguntas **sin** respuesta: 0.694
- **Abstención correcta** en preguntas sin respuesta: 2/2

> Si la similitud máxima de las preguntas sin respuesta es claramente menor que la de las preguntas con respuesta, un **umbral de similitud** permitiría descartarlas antes de llamar al LLM.

## Detalle por pregunta

### D1 · directa
**Pregunta:** ¿Qué pasa si una tirada tiene ventaja y desventaja a la vez?

**Respuesta esperada:** No se tiene ninguna de las dos y se tira solo 1d20, incluso si varias circunstancias dan desventaja y solo una da ventaja (o al revés).

| # | Sim. | Pág. | Sección |
|---|---|---|---|
| 1 | 0.823 | 8 | Cómo jugar > Las pruebas con d20 > Ventaja y desventaja |
| 2 | 0.803 | 8 | Cómo jugar > Las pruebas con d20 > Ventaja y desventaja |
| 3 | 0.750 | 200 | Glosario de reglas > Definiciones de las reglas |
| 4 | 0.713 | 6 | Cómo jugar > Las pruebas con d20 |
| 5 | 0.695 | 210 | Glosario de reglas > Definiciones de las reglas |

**Respuesta del sistema:**

Si las circunstancias hacen que una tirada tenga tanto ventaja como desventaja, no tendrá ninguna de las dos y solo tirarás 1d20; la ventaja y la desventaja en la misma tirada se anulan entre sí [1][3][5]. Esto es así incluso aunque varias circunstancias provoquen desventaja y solo una te otorgue ventaja, o viceversa [1].

**Veredicto del grupo:** ☐ Correcta  ☐ Parcial  ☐ Incorrecta

**Análisis (¿recuperó lo correcto? ¿citó bien? ¿inventó algo? ¿por qué falló?):**

_…_

### D3 · directa
**Pregunta:** ¿Cómo se calcula el daño de un crítico?

**Respuesta esperada:** Se tiran los dados de daño del ataque dos veces, se suman y se añaden los modificadores de siempre (p. ej., una daga hace 2d4 en vez de 1d4).

| # | Sim. | Pág. | Sección |
|---|---|---|---|
| 1 | 0.756 | 18 | Cómo jugar > Daño y curación > Críticos |
| 2 | 0.683 | 198 | Glosario de reglas > Definiciones de las reglas |
| 3 | 0.683 | 8 | Cómo jugar > Las pruebas con d20 > Tiradas de ataque |
| 4 | 0.671 | 18 | Cómo jugar > Daño y curación > Tiradas de daño |
| 5 | 0.669 | 19 | Cómo jugar > Daño y curación > Llegar a 0 puntos de golpe |

**Respuesta del sistema:**

Para calcular el daño de un crítico, debes tirar todos los dados de daño del ataque dos veces, sumar los resultados y luego añadir los modificadores pertinentes que correspondan como de costumbre [1][2]. Por ejemplo, si usas una daga, tiras 2d4 en lugar de 1d4 y le sumas el modificador por característica apropiado [1]. Si el ataque incluye dados de daño adicionales (como el Ataque furtivo del pícaro), también deberás tirarlos dos veces [1].

**Veredicto del grupo:** ☐ Correcta  ☐ Parcial  ☐ Incorrecta

**Análisis (¿recuperó lo correcto? ¿citó bien? ¿inventó algo? ¿por qué falló?):**

_…_

### M3 · combinar_fragmentos
**Pregunta:** Estoy concentrado en un conjuro y recibo 30 puntos de daño. ¿Qué tirada debo hacer y con qué CD?

**Respuesta esperada:** Una tirada de salvación de Constitución con CD 15: la CD es 10 o la mitad del daño (lo que sea mayor, máximo 30); la mitad de 30 es 15.

| # | Sim. | Pág. | Sección |
|---|---|---|---|
| 1 | 0.744 | 198 | Glosario de reglas > Definiciones de las reglas |
| 2 | 0.712 | 18 | Cómo jugar > Daño y curación > Tiradas de salvación y daño |
| 3 | 0.710 | 117 | Conjuros > Lanzar conjuros > Efectos |
| 4 | 0.705 | 131 | Conjuros > Descripciones de conjuros |
| 5 | 0.702 | 126 | Conjuros > Descripciones de conjuros |

**Respuesta del sistema:**

Si sufres daño mientras te concentras en un conjuro, debes superar una tirada de salvación de Constitución para mantener la concentración [1]. La Clase de Dificultad (CD) es de 10 o la mitad del daño sufrido (redondeando hacia abajo), lo que sea mayor, hasta un máximo de 30 [1]. Con 30 puntos de daño, la mitad es 15, por lo que la CD será 15 [1].

**Veredicto del grupo:** ☐ Correcta  ☐ Parcial  ☐ Incorrecta

**Análisis (¿recuperó lo correcto? ¿citó bien? ¿inventó algo? ¿por qué falló?):**

_…_

### N1 · sin_respuesta
**Pregunta:** ¿Cuáles son las estadísticas del Beholder?

**Respuesta esperada:** El SRD no incluye al Beholder: el sistema debe decir que no encuentra la información.

| # | Sim. | Pág. | Sección |
|---|---|---|---|
| 1 | 0.684 | 287 | Monstruos de la A a la Z > Behir |
| 2 | 0.674 | 288 | Monstruos de la A a la Z > Behir |
| 3 | 0.664 | 322 | Monstruos de la A a la Z > Esfinges |
| 4 | 0.654 | 283 | Monstruos de la A a la Z > Aboleth |
| 5 | 0.649 | 348 | Monstruos de la A a la Z > Mantoscuro |

**Respuesta del sistema:**

No encuentro esta información en el documento.

**Veredicto del grupo:** ☐ Correcta  ☐ Parcial  ☐ Incorrecta

**Análisis (¿recuperó lo correcto? ¿citó bien? ¿inventó algo? ¿por qué falló?):**

_…_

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
