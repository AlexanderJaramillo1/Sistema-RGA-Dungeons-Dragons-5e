# RAG sobre el SRD 5.2.1 de D&D (PostgreSQL + pgvector + Gemini)

Hace preguntas en lenguaje natural sobre el *Documento de referencia del sistema 5.2.1* (en español) y responde **citando los fragmentos y páginas** de donde saca la información. Si el documento no contiene la respuesta, lo dice.

> Decisiones de diseño, teoría y resultados de la evaluación: ver [`DOCUMENTACION.md`](DOCUMENTACION.md).

## Requisitos

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) en ejecución.
- Una API key gratuita de [Google AI Studio](https://aistudio.google.com/).

## Lanzarlo (3 pasos)

**1. Configura la clave.** Copia la plantilla y pega tu clave en `GEMINI_API_KEY`:

```bash
cp .env.example .env              # PowerShell: Copy-Item .env.example .env
```

**2. Levanta todo con un solo comando:**

```bash
docker compose up --build -d
```

Esto inicia PostgreSQL con pgvector y carga los 2039 fragmentos ya vectorizados (`db/init/02_seed.sql.gz`), sin gastar cuota de la API.

**3. Comprueba que está listo.** Debe aparecer `Ya en la BD: 2039 | Pendientes: 0`:
Si aparece Leyendo debe esperar a que termine de cargar la BD de 40 a 60 segundos

```bash
docker compose logs app
```

## Probarlo

```bash
docker compose exec app python -m src.ask "¿Qué es tener ventaja en una prueba de d20?"
```

Muestra los **fragmentos recuperados** (similitud, página, sección), la **respuesta con citas** `[n]` y las **fuentes**.

Más ejemplos:

```bash
# Pregunta que combina varios fragmentos
docker compose exec app python -m src.ask "¿Qué beneficios y restricciones tiene un bárbaro mientras está enfurecido?"

# Pregunta que NO está en el documento (debe decir que no la encuentra)
docker compose exec app python -m src.ask "¿Cuáles son las estadísticas del Beholder?"

# Modo interactivo
docker compose exec app python -m src.ask

# Solo ver qué fragmentos recupera (no llama al modelo)
docker compose exec app python -m src.ask "¿Qué es la ventaja?" --solo-fragmentos
```

## Evaluación (opcional)

Ejecuta las 13 preguntas de `eval/preguntas.json` y genera un informe en `eval/`:

```bash
docker compose exec app python -m src.evaluar --solo-recuperacion --etiqueta prueba
```

Quita `--solo-recuperacion` para que además genere las respuestas (gasta cuota de generación).

## Detener

```bash
docker compose down        # conserva los datos
docker compose down -v     # borra también la base de datos
```

## Si algo falla

| Síntoma | Causa probable y solución |
|---|---|
| `API key not valid` | La clave en `.env` es incorrecta, está vacía o tiene comillas/espacios. Corrígela y ejecuta `docker compose up -d` de nuevo. |
| `vector type not found in the database` | La base se creó vacía. Comprueba que `db/init/` contiene `01_schema.sql` y `02_seed.sql.gz`, y reinicia desde cero con `docker compose down -v` y `docker compose up --build -d`. |
| `429` / `RESOURCE_EXHAUSTED` | Límite de la capa gratuita de Gemini. Espera unos minutos; si es la cuota diaria, se reinicia al día siguiente. |
| `Pendientes` es mayor que 0 en el log | El seed no se cargó y la app está vectorizando desde cero (tarda varios días con la cuota gratuita). Revisa el punto de `vector type not found`. |
| El modelo no responde o tarda mucho | Prueba `python -m src.probar_modelos` (en local) o cambia `GEMINI_GEN_MODEL` en `.env`. |

## Estructura mínima

```
├── docker-compose.yml        # PostgreSQL + aplicación
├── .env.example              # plantilla de configuración
├── data/SP_SRD_CC_v5_2_1.pdf # documento fuente
├── db/init/                  # esquema (01) y datos vectorizados (02)
├── src/                      # código Python
└── eval/                     # preguntas e informes de evaluación
```

## Privacidad

El uso gratuito de la API de Gemini puede implicar que los datos enviados se usen para mejorar los servicios de Google. Por eso el corpus es un documento público: no envíes información personal ni privada. La API key vive solo en `.env`, que está fuera de git.

## Licencia y atribución

Esta obra incluye material procedente del documento de referencia del sistema 5.2.1 (“SRD 5.2.1”) de Wizards of the Coast LLC, disponible en https://www.dndbeyond.com/srd. La licencia sobre el SRD 5.2.1 se concede de acuerdo con la licencia internacional de atribución/reconocimiento 4.0 de Creative Commons, disponible en https://creativecommons.org/licenses/by/4.0/legalcode.
