# FinSight AI service — Hugging Face Spaces (Docker SDK) image.
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    HF_HOME=/app/.cache \
    SENTENCE_TRANSFORMERS_HOME=/app/.cache

WORKDIR /app

# libgomp1 is required by PyTorch (CPU) on slim images.
RUN apt-get update \
 && apt-get install -y --no-install-recommends libgomp1 \
 && rm -rf /var/lib/apt/lists/*

# Install CPU-only PyTorch first so pip doesn't pull the huge CUDA build,
# then the rest of the requirements (sentence-transformers reuses this torch).
COPY requirements.txt .
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu \
 && pip install --no-cache-dir -r requirements.txt

# App code
COPY . .

# Pre-download the embedding model at build time so the first request is fast,
# and make the cache readable by the Space's runtime user.
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')" \
 && chmod -R 777 /app/.cache

# Hugging Face Spaces routes traffic to port 7860.
EXPOSE 7860
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "7860"]
