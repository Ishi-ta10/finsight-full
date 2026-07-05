from uuid import uuid4

from sqlalchemy import text

from database import engine
from services.embeddings import embed_text, to_pgvector_literal


def ingest_chunks(chunks: list[dict]) -> int:
    """Embed and store a list of chunks into rag_documents.

    Each chunk is a dict: {"source": str, "text": str}. Returns the number of
    chunks inserted.
    """
    inserted = 0
    with engine.begin() as conn:
        for chunk in chunks:
            source = (chunk.get("source") or "unknown").strip()
            chunk_text = (chunk.get("text") or "").strip()
            if not chunk_text:
                continue
            embedding = to_pgvector_literal(embed_text(chunk_text))
            conn.execute(
                text(
                    """
                    INSERT INTO rag_documents (id, source, chunk_text, embedding)
                    VALUES (CAST(:id AS uuid), :source, :chunk_text,
                            CAST(:embedding AS vector))
                    """
                ),
                {
                    "id": str(uuid4()),
                    "source": source,
                    "chunk_text": chunk_text,
                    "embedding": embedding,
                },
            )
            inserted += 1
    return inserted


def search_similar_chunks(query: str, top_k: int = 3) -> list[dict]:
    """Return the top_k rag_documents chunks most similar to `query`.

    Uses the pgvector cosine-distance operator (<=>) for ranking. Returns a
    list of {"source", "chunk_text", "distance"} dicts (closest first).
    """
    embedding = to_pgvector_literal(embed_text(query))
    with engine.connect() as conn:
        rows = conn.execute(
            text(
                """
                SELECT source,
                       chunk_text,
                       embedding <=> CAST(:qvec AS vector) AS distance
                FROM rag_documents
                ORDER BY embedding <=> CAST(:qvec AS vector)
                LIMIT :top_k
                """
            ),
            {"qvec": embedding, "top_k": top_k},
        ).mappings().all()
    return [dict(r) for r in rows]
