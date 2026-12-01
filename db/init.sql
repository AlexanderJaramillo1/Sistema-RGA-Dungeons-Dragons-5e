-- Extensión de pgvector (tipo vector y operadores de distancia)
CREATE EXTENSION IF NOT EXISTS vector;

-- Un registro por fragmento (chunk): texto + metadatos + vector
CREATE TABLE IF NOT EXISTS chunks (
    id          BIGSERIAL PRIMARY KEY,
    documento   TEXT        NOT NULL,          -- nombre del archivo fuente
    pagina      INTEGER     NOT NULL,          -- página del PDF donde empieza el fragmento
    seccion     TEXT,                          -- encabezado/capítulo detectado (opcional)
    chunk_idx   INTEGER     NOT NULL,          -- orden del fragmento dentro del documento
    contenido   TEXT        NOT NULL,
    -- 768 dimensiones: gemini-embedding-001 permite reducir su salida (output_dimensionality).
    -- Con 768 cabemos holgados en el límite de 2000 dims que pgvector permite indexar con HNSW.
    embedding   vector(768) NOT NULL,
    creado_en   TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (documento, chunk_idx)              -- evita duplicados si se re-ingiere
);

-- Índice HNSW con distancia coseno (operador <=>).
-- Con ~1-2 mil fragmentos la búsqueda exacta también sería rápida; usamos HNSW
-- para poder explicarlo y justificarlo en la sustentación.
CREATE INDEX IF NOT EXISTS chunks_embedding_hnsw
    ON chunks USING hnsw (embedding vector_cosine_ops)
    WITH (m = 16, ef_construction = 64);
