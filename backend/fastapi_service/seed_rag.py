"""One-off script to seed CFPB financial-literacy chunks into rag_documents.

Run ONCE from backend/fastapi_service/ with the service venv active:

    python seed_rag.py

------------------------------------------------------------------------------
PASTE YOUR CFPB CHUNKS in the CHUNKS list below. Each entry is a dict:
    {"source": "<short label>", "text": "<the chunk text>"}
Aim for 5-10 short chunks copied from public-domain CFPB budgeting guides.
Two examples are included; replace/extend them with your own text.
------------------------------------------------------------------------------
"""

from services.rag import ingest_chunks

CHUNKS = [
    {
        "source": "CFPB - Building a budget",
        "text": (
            "A budget is a plan for how you will spend your money each month. "
            "Start by listing your income, then your fixed expenses like rent, "
            "and finally your variable expenses like groceries and entertainment."
        ),
    },
    {
        "source": "CFPB - Emergency savings",
        "text": (
            "An emergency fund helps you cover unexpected costs without going "
            "into debt. A common goal is to save enough to cover three to six "
            "months of essential expenses."
        ),
    },
    # <-- Add more CFPB chunks here (aim for 5-10 total).
]


if __name__ == "__main__":
    count = ingest_chunks(CHUNKS)
    print(f"Ingested {count} chunk(s) into rag_documents.")
