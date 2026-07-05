from decouple import Csv, config
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers import anomaly, chat

app = FastAPI(title="FinSight AI Service", version="0.1.0")

# Comma-separated origins of the deployed frontends (set via env in prod).
ALLOWED_ORIGINS = config(
    "ALLOWED_ORIGINS",
    default="http://localhost:3000,http://localhost:4200",
    cast=Csv(),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router)
app.include_router(anomaly.router)


@app.get("/health")
def health():
    return {"status": "ok"}
