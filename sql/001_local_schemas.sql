CREATE EXTENSION IF NOT EXISTS vector;

CREATE SCHEMA IF NOT EXISTS casos;
CREATE SCHEMA IF NOT EXISTS rag;

CREATE TABLE IF NOT EXISTS casos.registros_operativos (
    radicado_id UUID PRIMARY KEY,
    tipo TEXT NOT NULL CHECK (tipo IN ('Petición', 'Queja', 'Reclamo', 'Sugerencia')),
    estado TEXT NOT NULL CHECK (
        estado IN ('recibido', 'clasificado', 'revision', 'borrador', 'aprobado_localmente')
    ),
    confianza DOUBLE PRECISION NOT NULL CHECK (confianza >= 0 AND confianza <= 1),
    revision_requerida BOOLEAN NOT NULL DEFAULT TRUE,
    creado_en TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS rag.fuentes_aprobadas (
    source_id TEXT NOT NULL,
    version TEXT NOT NULL,
    titulo TEXT NOT NULL,
    tipo_fuente TEXT NOT NULL,
    ubicacion TEXT NOT NULL,
    revisor TEXT NOT NULL,
    estado_aprobacion TEXT NOT NULL CHECK (estado_aprobacion IN ('pendiente', 'aprobada', 'rechazada')),
    vigencia_desde DATE,
    vigencia_hasta DATE,
    PRIMARY KEY (source_id, version)
);

CREATE TABLE IF NOT EXISTS rag.fragmentos (
    chunk_id UUID PRIMARY KEY,
    source_id TEXT NOT NULL,
    version TEXT NOT NULL,
    ubicacion TEXT NOT NULL,
    texto_fragmento TEXT NOT NULL,
    embedding_model TEXT NOT NULL,
    embedding VECTOR(1024) NOT NULL,
    creado_en TIMESTAMPTZ NOT NULL DEFAULT now(),
    FOREIGN KEY (source_id, version)
        REFERENCES rag.fuentes_aprobadas (source_id, version)
);

CREATE INDEX IF NOT EXISTS fragmentos_embedding_idx
    ON rag.fragmentos USING hnsw (embedding vector_cosine_ops);
