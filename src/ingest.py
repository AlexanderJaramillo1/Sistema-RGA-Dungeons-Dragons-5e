"""Ingesta: PDF -> chunks -> embeddings (Gemini) -> PostgreSQL/pgvector.

Uso:
    python -m src.ingest --dry-run     # solo trocea y guarda data/chunks_preview.jsonl (sin API ni BD)
    python -m src.ingest               # ingesta completa (reanuda si se interrumpe)
    python -m src.ingest --reset       # borra la tabla y empieza de cero
"""
import argparse
import json
import time
from collections import Counter

from . import config
from .pdf_loader import load_and_chunk


def resumen(chunks):
    largos = [len(c.contenido) for c in chunks]
    print(f"Fragmentos: {len(chunks)}")
    print(f"Longitud (caracteres): min={min(largos)}  prom={sum(largos)//len(largos)}  max={max(largos)}")
    caps = Counter(c.seccion.split(" > ")[0] for c in chunks)
    print("Fragmentos por capítulo (top 8):", caps.most_common(8))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", default=config.PDF_PATH)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--reset", action="store_true")
    ap.add_argument("--max", type=int, default=None,
                    help="máximo de fragmentos a embeber en esta ejecución (deja cuota para preguntas)")
    args = ap.parse_args()

    print(f"Leyendo {args.pdf} ...")
    chunks = load_and_chunk(args.pdf)
    resumen(chunks)

    if args.dry_run:
        with open("data/chunks_preview.jsonl", "w", encoding="utf-8") as f:
            for c in chunks:
                f.write(json.dumps(c.__dict__, ensure_ascii=False) + "\n")
        print("Vista previa guardada en data/chunks_preview.jsonl (no se usó API ni BD).")
        return

    # Importes tardíos: el modo --dry-run no necesita estas dependencias.
    import psycopg
    from pgvector import Vector
    from pgvector.psycopg import register_vector
    from .embeddings import embed_texts, es_cuota_diaria

    with psycopg.connect(config.db_dsn()) as conn:
        register_vector(conn)
        if args.reset:
            conn.execute("TRUNCATE chunks RESTART IDENTITY")
            conn.commit()
            print("Tabla vaciada.")

        doc = chunks[0].documento
        hechos = {r[0] for r in conn.execute(
            "SELECT chunk_idx FROM chunks WHERE documento = %s", (doc,))}
        pendientes = [c for c in chunks if c.chunk_idx not in hechos]
        print(f"Ya en la BD: {len(hechos)} | Pendientes: {len(pendientes)}")
        if args.max:
            pendientes = pendientes[:args.max]
            print(f"Esta ejecución procesará como máximo {len(pendientes)} (--max).")

        bs = config.EMBED_BATCH_SIZE
        for i in range(0, len(pendientes), bs):
            lote = pendientes[i:i + bs]
            try:
                vecs = embed_texts([c.texto_para_embedding for c in lote])
            except Exception as e:
                if es_cuota_diaria(e):
                    print("\n⛔ Cuota DIARIA de embeddings agotada. El progreso está guardado.")
                    print("   Vuelve a ejecutar el mismo comando mañana: retomará donde quedó.")
                    break
                raise
            with conn.cursor() as cur:
                cur.executemany(
                    """INSERT INTO chunks (documento, pagina, seccion, chunk_idx, contenido, embedding)
                       VALUES (%s, %s, %s, %s, %s, %s)
                       ON CONFLICT (documento, chunk_idx) DO NOTHING""",
                    [(c.documento, c.pagina, c.seccion, c.chunk_idx, c.contenido, Vector(v))
                     for c, v in zip(lote, vecs)],
                )
            conn.commit()                        # commit por lote => se puede reanudar
            print(f"  [{min(i + bs, len(pendientes))}/{len(pendientes)}] lote guardado")
            time.sleep(config.EMBED_PAUSE_SECONDS)   # respeta el límite por minuto

        total = conn.execute("SELECT count(*) FROM chunks").fetchone()[0]
        print(f"Listo. Total de fragmentos en la BD: {total}")


if __name__ == "__main__":
    main()
