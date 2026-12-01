"""Configuración central: todo se lee de variables de entorno (.env)."""
import os
from dotenv import load_dotenv

load_dotenv()

# --- Gemini ---
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
EMBED_MODEL = os.getenv("GEMINI_EMBED_MODEL", "gemini-embedding-001")
# Lista de modelos separados por coma: se prueba en orden hasta que uno responda.
GEN_MODELS = [m.strip() for m in
              os.getenv("GEMINI_GEN_MODEL", "gemini-3.5-flash-lite,gemini-3.8-flash,gemini-3.6-flash").split(",")
              if m.strip()]
EMBED_DIM = int(os.getenv("EMBED_DIM", "768"))

# --- PostgreSQL (el contenedor expone el puerto en localhost) ---
DB_HOST = os.getenv("POSTGRES_HOST", "localhost")
DB_PORT = os.getenv("POSTGRES_PORT", "5432")
DB_USER = os.getenv("POSTGRES_USER", "rag")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "rag")
DB_NAME = os.getenv("POSTGRES_DB", "ragdb")


def db_dsn() -> str:
    return f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"


# --- Ingesta ---
PDF_PATH = os.getenv("PDF_PATH", "data/SP_SRD_CC_v5_2_1.pdf")
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "1000"))          # caracteres (~250 tokens)
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "150"))     # ~15 % de solapamiento
MIN_SECTION_CHARS = int(os.getenv("MIN_SECTION_CHARS", "300"))
EMBED_BATCH_SIZE = int(os.getenv("EMBED_BATCH_SIZE", "20"))
EMBED_PAUSE_SECONDS = float(os.getenv("EMBED_PAUSE_SECONDS", "2"))

# --- Recuperación / generación ---
TOP_K = int(os.getenv("TOP_K", "5"))                 # fragmentos que se envían al LLM
HNSW_EF_SEARCH = int(os.getenv("HNSW_EF_SEARCH", "100"))  # más alto = mejor recall, algo más lento

# Tiempo máximo por petición a Gemini (ms). Evita que una llamada quede colgada para siempre.
HTTP_TIMEOUT_MS = int(os.getenv("HTTP_TIMEOUT_MS", "40000"))
