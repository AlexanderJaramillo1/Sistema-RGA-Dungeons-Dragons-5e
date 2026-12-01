"""Recuperación: pregunta -> embedding -> búsqueda por similitud en pgvector.

Métrica: distancia coseno (operador <=>), la misma con la que se creó el índice HNSW
(vector_cosine_ops). Si la métrica de la consulta no coincide con la del índice,
PostgreSQL ignora el índice y hace búsqueda exacta.
  similitud = 1 - distancia_coseno   (1 = idéntico, 0 = ortogonal)
"""
import psycopg
from pgvector import Vector
from pgvector.psycopg import register_vector

from . import config
from .embeddings import embed_query

SQL = """
SELECT documento, pagina, seccion, contenido,
       1 - (embedding <=> %(q)s) AS similitud
FROM chunks
ORDER BY embedding <=> %(q)s      -- el ORDER BY con <=> es lo que usa el índice HNSW
LIMIT %(k)s
"""


def buscar(pregunta: str, k: int | None = None) -> list[dict]:
    k = k or config.TOP_K
    q = Vector(embed_query(pregunta))
    with psycopg.connect(config.db_dsn()) as conn:
        register_vector(conn)
        # ef_search: tamaño de la lista de candidatos al recorrer el grafo HNSW (por defecto 40)
        conn.execute(f"SET hnsw.ef_search = {int(config.HNSW_EF_SEARCH)}")
        rows = conn.execute(SQL, {"q": q, "k": k}).fetchall()
    return [
        {"documento": r[0], "pagina": r[1], "seccion": r[2],
         "contenido": r[3], "similitud": float(r[4])}
        for r in rows
    ]
