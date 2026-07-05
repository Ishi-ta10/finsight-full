---
title: FinSight AI Service
emoji: 📊
colorFrom: indigo
colorTo: purple
sdk: docker
app_port: 7860
pinned: false
---

# FinSight AI Service

FastAPI microservice for the FinSight platform:

- LangGraph tool-calling agent (Groq LLM)
- RAG over CFPB documents via pgvector
- Isolation Forest anomaly detection

Endpoints: `POST /chat/message`, `POST /anomaly/scan/{user_id}`, `GET /health`.

Configure secrets (Settings → Variables and secrets): `DB_NAME`, `DB_USER`,
`DB_PASSWORD`, `DB_HOST`, `DB_PORT`, `GROQ_API_KEY`, `GROQ_MODEL`,
`ALLOWED_ORIGINS`.
