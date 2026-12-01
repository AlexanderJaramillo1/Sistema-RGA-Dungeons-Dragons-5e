CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS chunks (
    id          BIGSERIAL PRIMARY KEY,
    documento   TEXT        NOT NULL,
    pagina      INTEGER     NOT NULL,
    seccion     TEXT,
    chunk_idx   INTEGER     NOT NULL,
    contenido   TEXT        NOT NULL,
    embedding   vector(768) NOT NULL,
    creado_en   TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (documento, chunk_idx)
);

CREATE INDEX IF NOT EXISTS chunks_embedding_hnsw
    ON chunks USING hnsw (embedding vector_cosine_ops)
    WITH (m = 16, ef_construction = 64);
