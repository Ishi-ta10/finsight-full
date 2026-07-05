"""Seed the RAG knowledge base (rag_documents) from a plain text file.

Run once, from backend/fastapi_service/ with the service venv active:

    python seed_data/seed_rag.py

File format (seed_data/cfpb_chunks.txt):
  - Each chunk is preceded by a line "SOURCE: <name>".
  - Chunks are separated by a line containing only "---".
This script re-creates the knowledge base (deletes existing rag_documents
rows first) so it is safe to run repeatedly.
"""

import sys
from pathlib import Path

# Make the fastapi_service root importable when run as a plain script.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import text  # noqa: E402
from database import engine  # noqa: E402
from services.rag import ingest_chunks  # noqa: E402

CHUNKS_FILE = Path(__file__).resolve().parent / "cfpb_chunks.txt"


def parse_chunks(path: Path) -> list[dict]:
    """Parse the chunks file into a list of {"source", "text"} dicts."""
    raw = path.read_text(encoding="utf-8")

    blocks: list[list[str]] = []
    current: list[str] = []
    for line in raw.splitlines():
        if line.strip() == "---":
            if current:
                blocks.append(current)
                current = []
        else:
            current.append(line)
    if current:
        blocks.append(current)

    chunks: list[dict] = []
    for block in blocks:
        source = "CFPB"
        body_lines: list[str] = []
        for line in block:
            if line.strip().upper().startswith("SOURCE:"):
                source = line.split(":", 1)[1].strip() or "CFPB"
            else:
                body_lines.append(line)
        body = "\n".join(body_lines).strip()
        if body:
            chunks.append({"source": source, "text": body})
    return chunks


def main() -> None:
    if not CHUNKS_FILE.exists():
        raise SystemExit(
            f"Chunks file not found: {CHUNKS_FILE}\n"
            "Create it with your CFPB chunks (see the format in this script)."
        )

    chunks = parse_chunks(CHUNKS_FILE)
    if not chunks:
        raise SystemExit("No chunks parsed. Check the file format (SOURCE: / --- lines).")

    # Idempotent: replace the previously seeded knowledge base.
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM rag_documents"))

    count = ingest_chunks(chunks)
    print(f"Ingested {count} chunk(s) into rag_documents:")
    for c in chunks:
        preview = " ".join(c["text"].split())[:70]
        print(f"  - [{c['source']}] {preview}...")


if __name__ == "__main__":
    main()
