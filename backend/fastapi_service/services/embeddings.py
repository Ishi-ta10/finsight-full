from sentence_transformers import SentenceTransformer

# all-MiniLM-L6-v2 -> 384-dimensional embeddings, matching the vector(384)
# columns in transaction_embeddings and rag_documents.
_MODEL_NAME = "all-MiniLM-L6-v2"
EMBEDDING_DIM = 384

# Loaded ONCE at import time. Model loading is slow, so we never re-load it
# per request; the same instance is reused for every embed_text() call.
_model = SentenceTransformer(_MODEL_NAME)


def embed_text(text: str) -> list[float]:
    """Encode a string into a 384-dim embedding vector (list of floats)."""
    vector = _model.encode(text or "", convert_to_numpy=True)
    return vector.astype(float).tolist()


def to_pgvector_literal(vector: list[float]) -> str:
    """Format a Python float list as a pgvector text literal: "[v1,v2,...]".

    Used with `CAST(:param AS vector)` in raw SQL since we are not using a
    Python pgvector ORM adapter.
    """
    return "[" + ",".join(f"{v:.8f}" for v in vector) + "]"
