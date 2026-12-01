"""Cliente de embeddings de Gemini con reintentos (capa gratuita)."""
import math

from google import genai
from google.genai import types
from tenacity import (retry, retry_if_exception, stop_after_attempt,
                      wait_exponential)

from . import config

_client = None


def _get_client():
    global _client
    if _client is None:
        if not config.GEMINI_API_KEY:
            raise RuntimeError("Falta GEMINI_API_KEY en el archivo .env")
        opts = {"timeout": config.HTTP_TIMEOUT_MS}
        try:   # sin reintentos ocultos del SDK: los controlamos nosotros con tenacity
            opts["retry_options"] = types.HttpRetryOptions(attempts=1)
        except AttributeError:
            pass
        _client = genai.Client(api_key=config.GEMINI_API_KEY,
                               http_options=types.HttpOptions(**opts))
    return _client


def es_cuota_diaria(exc: Exception) -> bool:
    """True si el 429 es por la cuota DIARIA: esperar unos segundos no sirve de nada."""
    msg = str(exc)
    return "PerDay" in msg or "per day" in msg.lower()


def _retryable(exc: Exception) -> bool:
    """Se reintenta el 429 por minuto y los 5xx transitorios; la cuota diaria NO."""
    if es_cuota_diaria(exc):
        return False
    code = getattr(exc, "code", None)
    return code in (429, 500, 503) or "RESOURCE_EXHAUSTED" in str(exc)


def _normalize(v: list[float]) -> list[float]:
    # Con output_dimensionality < 3072 el vector no sale normalizado: lo hacemos aquí.
    norm = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / norm for x in v]


@retry(
    retry=retry_if_exception(_retryable),
    wait=wait_exponential(multiplier=2, min=5, max=120),   # 5s, 8s, 16s, ... hasta 120s
    stop=stop_after_attempt(8),
    before_sleep=lambda rs: print(f"   ⏳ Límite/err. transitorio; reintento #{rs.attempt_number} en breve..."),
    reraise=True,
)
def embed_texts(texts: list[str], task_type: str = "RETRIEVAL_DOCUMENT") -> list[list[float]]:
    """Embebe una lista de textos en UNA sola petición (lote).
    task_type: RETRIEVAL_DOCUMENT para fragmentos, RETRIEVAL_QUERY para preguntas."""
    resp = _get_client().models.embed_content(
        model=config.EMBED_MODEL,
        contents=texts,
        config=types.EmbedContentConfig(
            task_type=task_type,
            output_dimensionality=config.EMBED_DIM,
        ),
    )
    return [_normalize(list(e.values)) for e in resp.embeddings]


def embed_query(question: str) -> list[float]:
    return embed_texts([question], task_type="RETRIEVAL_QUERY")[0]
