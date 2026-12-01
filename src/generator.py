"""Generación: construye el prompt aumentado y llama a Gemini."""
from google.genai import types
from tenacity import retry, retry_if_exception, stop_after_attempt, wait_exponential

from . import config
from .embeddings import _get_client, es_cuota_diaria

NO_INFO = "No encuentro esta información en el documento."

SYSTEM = f"""Eres un asistente que responde preguntas sobre el Documento de Referencia del Sistema (SRD) 5.2.1 de Dungeons & Dragons, en español.

Reglas estrictas:
1. Responde ÚNICAMENTE con la información de los fragmentos del CONTEXTO. No uses conocimiento externo.
2. Después de cada afirmación cita el fragmento que la respalda con su número entre corchetes, por ejemplo [1] o [2][3].
3. Si el CONTEXTO no contiene la respuesta, o solo la contiene en parte, dilo explícitamente. Si no hay nada útil, responde exactamente: "{NO_INFO}"
4. No inventes reglas, cifras ni nombres. Si dudas, indica la duda.
5. Sé claro y conciso."""


def construir_prompt(pregunta: str, fragmentos: list[dict]) -> str:
    """Aumenta la pregunta con los fragmentos recuperados, numerados para poder citarlos."""
    bloques = []
    for i, f in enumerate(fragmentos, 1):
        bloques.append(f"[{i}] (Página {f['pagina']} · {f['seccion']})\n{f['contenido']}")
    contexto = "\n\n".join(bloques)
    return f"CONTEXTO:\n{contexto}\n\nPREGUNTA: {pregunta}\n\nRESPUESTA:"


def _limite_por_minuto(exc: Exception) -> bool:
    return getattr(exc, "code", None) == 429 and not es_cuota_diaria(exc)


@retry(
    retry=retry_if_exception(_limite_por_minuto),
    wait=wait_exponential(multiplier=2, min=8, max=30),
    stop=stop_after_attempt(3),
    before_sleep=lambda rs: print(f"   ⏳ Límite por minuto; reintento #{rs.attempt_number}..."),
    reraise=True,
)
def _llamar(modelo: str, prompt: str) -> str:
    resp = _get_client().models.generate_content(
        model=modelo,
        contents=prompt,
        config=types.GenerateContentConfig(system_instruction=SYSTEM, temperature=0.2),
    )
    return (resp.text or "").strip() or "(El modelo no devolvió texto; revisa los filtros de seguridad.)"


def _pasar_al_siguiente(exc: Exception) -> bool:
    """Modelo inexistente, saturado, sin cuota o que no responde a tiempo."""
    nombre = type(exc).__name__.lower()
    return (getattr(exc, "code", None) in (404, 429, 500, 503, 504)
            or "timeout" in nombre or "timed out" in str(exc).lower())


def generar(pregunta: str, fragmentos: list[dict]) -> str:
    """Prueba los modelos de GEMINI_GEN_MODEL en orden hasta que uno responda."""
    prompt = construir_prompt(pregunta, fragmentos)
    ultimo_error = None
    for modelo in config.GEN_MODELS:
        try:
            print(f"   → consultando {modelo} (máx. {config.HTTP_TIMEOUT_MS // 1000} s)...")
            texto = _llamar(modelo, prompt)
            print(f"(respondido con {modelo})")
            return texto
        except Exception as e:
            if _pasar_al_siguiente(e):
                print(f"   ⚠ {modelo} no respondió ({type(e).__name__}); pruebo el siguiente modelo...")
                ultimo_error = e
                continue
            raise
    raise ultimo_error
