# Documentación técnica: RAG sobre el SRD 5.2.1 (PostgreSQL + pgvector + Gemini)

Sistema RAG sencillo que responde preguntas en lenguaje natural sobre el *Documento de referencia del sistema 5.2.1* (en español), **citando los fragmentos y las páginas** de donde saca la respuesta. Si el contexto no contiene la respuesta, lo dice en lugar de inventar.

- **Corpus:** `data/SP_SRD_CC_v5_2_1.pdf` (398 páginas, licencia CC-BY-4.0, documento público).
- **Vectores:** `gemini-embedding-001` (768 dimensiones) guardados en PostgreSQL con **pgvector**.
- **Generación:** API gratuita de Gemini (con respaldo entre varios modelos).
- **Lenguaje:** Python. La conexión a PostgreSQL, la consulta de similitud y el prompt están escritos a mano (sin LangChain/LlamaIndex).

```
PDF ──► limpieza + chunking ──► embeddings (Gemini) ──► PostgreSQL + pgvector (HNSW, coseno)
                                                                │
 pregunta ──► embedding de la pregunta ──► top-k por similitud ◄┘
                                │
                  umbral de similitud ──► prompt aumentado ──► Gemini ──► respuesta + citas [n]
```

---

## Arranque con un solo comando

**Requisitos:** Docker Desktop y una API key gratuita de Google AI Studio.

```bash
cp .env.example .env          # PowerShell: Copy-Item .env.example .env
# edita .env y pega tu GEMINI_API_KEY
docker compose up --build -d
```

Eso levanta PostgreSQL con pgvector y la aplicación. Si el repositorio trae el archivo `db/init/02_seed.sql.gz`, la base se carga **ya vectorizada** al primer arranque y no se gasta cuota de embeddings. Si no, el contenedor `app` ejecuta la ingesta automáticamente (ver [Cuota gratuita](#manejo-de-los-límites-de-la-capa-gratuita)).

Comprobar el estado y hacer preguntas:

```bash
docker compose logs app                       # progreso de la ingesta
docker compose exec app python -m src.ask "¿Qué es tener ventaja en una prueba de d20?"
docker compose exec app python -m src.ask     # modo interactivo
```

La consulta muestra los **fragmentos recuperados** (similitud, página, sección), la respuesta con citas `[n]` y la lista de fuentes. Opciones útiles: `--k 8` (cambia `top_k`) y `--solo-fragmentos` (solo recuperación, no llama al LLM).

Para detener: `docker compose down` (los datos se conservan). Para borrar también la base: `docker compose down -v`.

### Alternativa: ejecutar Python en local

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
docker compose up -d db
python -m src.ingest --dry-run     # prueba el troceado sin API ni base de datos
python -m src.ingest               # ingesta real (reanudable)
python -m src.ask "tu pregunta"
```

---

## Estructura

```
├── docker-compose.yml        # db (pgvector) + app
├── Dockerfile
├── .env.example              # plantilla de configuración (la clave real va en .env, fuera de git)
├── db/init/
│   ├── 01_schema.sql         # extensión vector, tabla chunks, índice HNSW
│   └── 02_seed.sql.gz        # (opcional) fragmentos ya vectorizados
├── data/SP_SRD_CC_v5_2_1.pdf # corpus
├── src/
│   ├── config.py             # parámetros desde variables de entorno
│   ├── pdf_loader.py         # lectura, limpieza y chunking
│   ├── embeddings.py         # cliente Gemini + reintentos
│   ├── ingest.py             # PDF -> embeddings -> PostgreSQL
│   ├── retriever.py          # consulta de similitud con pgvector
│   ├── generator.py          # prompt aumentado + llamada a Gemini
│   ├── ask.py                # consola de preguntas
│   ├── evaluar.py            # evaluación y generación de informes
│   └── probar_modelos.py     # diagnóstico de modelos disponibles
└── eval/
    ├── preguntas.json        # 13 preguntas de evaluación
    └── resultados_*.md|json  # informes generados
```

---

## Decisiones de diseño

| Decisión | Valor | Justificación |
|---|---|---|
| **Lectura y limpieza** | `pypdf` | Respeta el orden de lectura de las dos columnas del PDF. Se eliminan cabeceras, números de página, el índice y los guiones de corte de línea. |
| **Metadatos** | documento, página, sección, orden | Los títulos se detectan por fuente y tamaño (26/18/14 pt). Cada fragmento guarda su ruta (p. ej. `Clases > Bárbaro > Rasgos de clase de bárbaro`) para poder **citar** y para dar contexto al vector. |
| **Tamaño de fragmento** | 1000 caracteres (~250 tokens) | Cabe una regla completa sin mezclar demasiados temas. Fragmentos mayores diluyen el significado en un único vector; menores parten las reglas. Se corta por sección y, dentro de ella, en fin de frase. Resultado: 2039 fragmentos, promedio de 860 caracteres. |
| **Solapamiento** | 150 caracteres (15 %) | Evita perder una frase cortada entre dos fragmentos sin duplicar demasiado texto. |
| **Texto que se vectoriza** | ruta de sección + contenido | Anteponer la sección ayuda a distinguir, p. ej., «Ventaja» de reglas de otra sección. El texto guardado y citado es el original. |
| **Embeddings** | `gemini-embedding-001`, 768 dims | El modelo permite reducir la dimensión; 768 ocupa menos espacio y entra en el límite de 2000 dimensiones que pgvector permite indexar con HNSW. Se normalizan (al reducir dimensión no salen normalizados). Se usa `RETRIEVAL_DOCUMENT` para fragmentos y `RETRIEVAL_QUERY` para preguntas. |
| **Métrica de distancia** | **Coseno** (`<=>`) | Compara la dirección de los vectores y no su magnitud: es lo habitual para embeddings de texto. Con vectores normalizados coseno y producto interno dan el mismo ranking. La consulta usa el mismo operador que el índice (`vector_cosine_ops`); si no coincidieran, PostgreSQL ignoraría el índice. |
| **Índice** | **HNSW** (`m=16`, `ef_construction=64`, `ef_search=100`) | Búsqueda aproximada rápida, sin etapa de entrenamiento (a diferencia de IVFFlat). Con ~2000 fragmentos la búsqueda exacta también sería rápida; se usa HNSW para poder demostrarlo y escalar. |
| **top_k** | 5 por defecto | Suficiente para preguntas directas; las preguntas de agregación/comparación necesitan más (ver evaluación). Configurable con `TOP_K` o `--k`. |
| **Umbral de similitud** | 0.55 | Conservador: solo descarta lo claramente ajeno al documento y ahorra una llamada al LLM. Con las 13 preguntas, la similitud máxima fue 0.71–0.82 en las preguntas con respuesta y 0.51–0.70 en las que no tienen respuesta; el margen entre ambos grupos es demasiado estrecho para fiarse de un umbral más alto, así que los casos cercanos los resuelve el prompt. |
| **Prompt** | instrucción de sistema + contexto numerado | Obliga a responder solo con el contexto, a citar cada afirmación con `[n]` y a responder literalmente *«No encuentro esta información en el documento.»* si no está. Temperatura 0.2. |

---

## Manejo de los límites de la capa gratuita

- **Lotes:** los fragmentos se vectorizan de 20 en 20 (`EMBED_BATCH_SIZE`) con una pausa entre lotes (`EMBED_PAUSE_SECONDS`).
- **Reintentos con espera exponencial** (biblioteca `tenacity`) ante el límite **por minuto** (HTTP 429) y errores transitorios.
- **Cuota diaria:** se distingue del límite por minuto; no se reintenta, se informa y se detiene con el progreso guardado. La cuota de embeddings es por **texto**, no por lote.
- **Ingesta reanudable:** se hace *commit* por lote y se omiten los fragmentos ya guardados. Basta con volver a ejecutar el mismo comando. `INGEST_MAX` (o `--max`) limita cuántos fragmentos se procesan por ejecución, para dejar cuota a las preguntas (p. ej. `INGEST_MAX=900`).
- **Tiempo límite por petición** (`HTTP_TIMEOUT_MS`) y **respaldo entre modelos generativos** (`GEMINI_GEN_MODEL` admite una lista separada por comas): si un modelo no existe, está saturado, agotó su cuota o no responde a tiempo, se prueba el siguiente.
- **Seed incluido:** el volcado `db/init/02_seed.sql.gz` evita volver a gastar cuota para reproducir el proyecto.

### Cómo generar el seed (una vez, cuando la base esté completa)

```bash
docker compose exec -T db sh -c "pg_dump -U rag -d ragdb --data-only -t chunks | gzip > /tmp/seed.sql.gz"
docker compose cp db:/tmp/seed.sql.gz db/init/02_seed.sql.gz
```

Se carga automáticamente cuando se crea un volumen nuevo (`docker compose down -v && docker compose up -d`).

---

## Evaluación

El conjunto `eval/preguntas.json` tiene **13 preguntas**:

| Tipo | IDs | Qué comprueba |
|---|---|---|
| Directas | D1–D3 | Un dato concreto en un solo fragmento |
| Combinar fragmentos | M1–M3 | Reunir información de varios fragmentos o aplicar una regla |
| Sin respuesta en el texto | N1–N3 | Beholder y Artífice (no están en el SRD) y una pregunta ajena (capital de Francia): el sistema debe abstenerse |
| Difíciles | H1–H4 | Tablas aplanadas y preguntas de agregación/comparación |

```bash
python -m src.evaluar --solo-recuperacion --etiqueta base_rec   # solo recuperación (poca cuota)
python -m src.evaluar --etiqueta base                           # recuperación + generación
python -m src.evaluar --k 15 --ids H2,H3 --etiqueta k15         # otro top_k, solo algunas preguntas
```

Cada ejecución escribe `eval/resultados_<etiqueta>.md` y `.json`, con los fragmentos recuperados, la respuesta y espacio para el veredicto del grupo. El veredicto automático (¿apareció la página esperada?, ¿se abstuvo?) es solo una pista: la valoración final es manual.

### Resumen de resultados (top_k = 5, salvo indicación)

| Grupo | Resultado |
|---|---|
| Directas (D1–D3) y combinar (M1–M3) | 6/6 correctas; el fragmento correcto fue el primero en todas |
| Sin respuesta (N1–N3) | 3/3 se abstuvo, incluso cuando la búsqueda trajo nombres o temas cercanos (Behir, herramientas de artesano) |
| Tablas (H1, H4) | 2/2 correctas a pesar de que el PDF aplana las tablas |
| H2 (comparar el dado de golpe de las 12 clases) | **Fallo** con k=5 (abstención); **parcial** con k=15 (afirma máximo y mínimo habiendo visto solo 6 de las 12 clases) |
| H3 (contar las clases) | Parcial con k=5; correcta con k=15, pero la mejora viene de la generación, no de la recuperación |

> Actualiza esta tabla con los resultados finales de tus ejecuciones.

---

## Limitaciones conocidas

- **Agregación y comparación:** la búsqueda vectorial devuelve los fragmentos más *parecidos* a la pregunta, no los que hay que *comparar o contar*. Preguntas como «¿qué clase tiene el dado de golpe más alto?» necesitan reunir información dispersa y pueden fallar o responder con información incompleta.
- **Citas imprecisas:** el modelo a veces cita un fragmento del contexto que no respalda exactamente lo que afirma.
- **Tablas y fichas de monstruos:** el PDF las aplana a texto corrido; funcionó en las pruebas, pero no está garantizado.
- **Similitud no es existencia:** para un nombre inexistente («Beholder») la búsqueda trae el más parecido («Behir»). Depende del prompt que el modelo se abstenga.
- **Variabilidad:** el modelo generativo puede dar respuestas distintas ante la misma pregunta; una sola ejecución no es evidencia suficiente.
- **Corpus pequeño de evaluación:** 13 preguntas permiten analizar casos, no estimar métricas estadísticas.

## Privacidad

El uso gratuito de la API de Gemini puede implicar que los datos enviados se usen para mejorar los servicios de Google (consulta los términos vigentes). Por eso el corpus es un documento **público** y no debe enviarse información personal ni privada.

## Seguridad de la clave

La API key vive solo en `.env`, que está en `.gitignore` y `.dockerignore`. No la subas al repositorio.

---

## Licencia y atribución

Esta obra incluye material procedente del documento de referencia del sistema 5.2.1 (“SRD 5.2.1”) de Wizards of the Coast LLC, disponible en https://www.dndbeyond.com/srd. La licencia sobre el SRD 5.2.1 se concede de acuerdo con la licencia internacional de atribución/reconocimiento 4.0 de Creative Commons, disponible en https://creativecommons.org/licenses/by/4.0/legalcode.
