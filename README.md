**FinSight — AI-Powered Personal Finance Platform
**

What it is
FinSight is a full-stack, AI-driven personal finance platform where a conversational assistant is the primary way users interact with their money data — not a bolt-on chatbot. It combines a customer dashboard, an internal fintech-style ops console, classical machine learning for fraud/anomaly detection, and an agentic LLM that answers questions by running real queries against a live database and citing sourced financial guidance.
It's built as a production-grade portfolio project that deliberately demonstrates three skill areas working together: full-stack breadth, classical ML, and agentic AI on real data.


What it does
For customers (Next.js dashboard)
Track accounts, transactions, budgets, and savings goals.
Visualize spending by category with interactive time ranges (month / 3M / 6M).
Budget-vs-actual tracking with progress bars; savings-goal progress.
A conversational assistant that can answer "How much did I spend on dining this month?", "Am I on track with my budgets?", or "How do I build an emergency fund?" — by calling real tools, not guessing.
AI / ML layer (FastAPI service)
Proactive anomaly detection — an Isolation Forest flags unusual transactions (e.g., a $1,500 charge in a category that's normally $15–80) before the user asks.
Agentic tool-calling — a LangGraph agent chooses and invokes functions (get_spending_by_category, get_budget_status, simulate_savings_goal, get_recent_anomalies, search_financial_knowledge) that hit the real Postgres database, then explains results in plain language and cites the data source.
RAG grounding — financial-literacy answers are retrieved from real CFPB guidance stored as vector embeddings, so advice is sourced and defensible rather than generic LLM output.
For internal staff (Angular admin panel)
Cross-user oversight (simulating how real fintechs separate customer apps from internal tooling): total users, unreviewed flagged transactions, monthly volume; a searchable user table; and a flagged-transactions review queue where ops can mark anomalies as reviewed.
Architecture
Two backend services, one database. Django owns transactional/business logic and auth; FastAPI owns AI/ML orchestration. Both read/write the same Supabase Postgres instance. The database was deliberately consolidated — JSONB replaces MongoDB, pgvector replaces a separate vector DB, and plain tables replace Redis — to reduce service sprawl and demonstrate architectural judgment.
Tech stack
Layer	Technology
Customer frontend	Next.js (App Router) · TypeScript · Tailwind CSS v4 · Recharts · lucide-react · axios · React Context auth
Admin panel	Angular (standalone components) · Angular Material · SCSS · RxJS · functional guards/interceptors
Core backend	Django · Django REST Framework (token auth, 
IsAuthenticated/IsAdminUser)
AI backend	FastAPI · Uvicorn · SQLAlchemy (Core / raw SQL) · psycopg2
Agent / LLM	LangGraph (tool-calling agent) · LangChain · Groq API (Llama 3.3 70B)
Embeddings / RAG	sentence-transformers 
all-MiniLM-L6-v2 (384-dim, runs locally) · pgvector cosine search (<=>)
Classical ML	scikit-learn — Isolation Forest (anomaly detection), StandardScaler; roadmap: KMeans/PCA clustering, gradient-boosting forecasting, TF-IDF/Naive Bayes categorization
Database	PostgreSQL via Supabase · pgvector · JSONB · HNSW vector indexes · GIN/partial/composite indexes · triggers
Config / infra	python-decouple (.env) · CORS · roadmap: Docker, GitHub Actions CI/CD, deploy to Vercel + Render
Engineering & security highlights
Data isolation: every customer endpoint is scoped to request.user; admin endpoints require is_staff. The AI agent enforces the authenticated user_id via a server-set context variable, so the LLM cannot be tricked into reading another user's data.
Unmanaged models: Django models map to Supabase tables with managed = False, so the schema is owned by SQL/pgvector while the ORM still provides clean access.
Verifiable AI: the chat API returns a tools_used list, proving the agent actually invoked tools rather than hallucinating numbers — the key differentiator from a "thin LLM wrapper."
Resilience: the agent retries transient Groq tool-parsing errors and degrades gracefully instead of 500-ing.
Cost-conscious: entirely free-tier / open-source — local embeddings avoid paid embedding APIs, and one Postgres instance avoids multi-service hosting costs.
Business impact / real-world relevance
Fraud & anomaly detection at scale: proactively surfacing unusual charges is exactly what banks and fintechs do to cut fraud losses and build trust — here it's demonstrated end-to-end from ML model → flag table → ops review queue.
AI as an actionable interface: instead of dashboards users must interpret, the assistant does the analysis on real data and explains it — a pattern fintechs are racing toward to reduce support load and improve engagement.
Defensible, compliant advice: RAG grounding in public CFPB material means financial guidance is sourced and auditable, which matters in a regulated industry where "the model said so" is not acceptable.
Operational separation: splitting a customer app from an internal ops console mirrors real fintech org/security boundaries (customer UX vs. data-dense internal tooling with RBAC).
Architectural efficiency: consolidating storage and using free/open tooling shows how to ship AI features without runaway infrastructure cost — a real constraint for startups and enterprises alike.
One-line summary (resume-ready): A production-style fintech platform where a LangGraph agent performs tool-calling over live PostgreSQL data, scikit-learn flags spending anomalies, and pgvector-backed RAG grounds financial advice — delivered through a Next.js customer dashboard and an Angular ops console over Django + FastAPI services.
 
