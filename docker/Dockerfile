FROM python:3.11-slim AS base

RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 libglib2.0-0 && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY pyproject.toml .
RUN pip install --no-cache-dir uv && \
    uv pip install --system --no-cache ".[cuda]" fastapi uvicorn httpx 2>/dev/null || \
    uv pip install --system --no-cache . fastapi uvicorn httpx

COPY src/ src/
COPY configs/ configs/
COPY scripts/ scripts/

RUN useradd -m -u 1000 carlaair

ENV ANIMA_SIM_CARLAAIR_BINARY_ROOT=""
ENV ANIMA_SIM_CARLAAIR_COMPUTE_BACKEND="auto"

EXPOSE 8080 2000 2001 41451

USER carlaair

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import httpx; r=httpx.get('http://localhost:8080/healthz'); assert r.status_code==200"

CMD ["uvicorn", "anima_sim_carlaair.api.server:app", "--host", "0.0.0.0", "--port", "8080"]
