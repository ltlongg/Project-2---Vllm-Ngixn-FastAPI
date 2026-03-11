# ─── Multi-stage Dockerfile for FastAPI API Wrapper ───────────
# Stage 1: Install dependencies
# Stage 2: Copy app code and run

FROM python:3.11-slim AS base

# Prevent Python from writing .pyc files and enable unbuffered output
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# ─── Stage: Dependencies ─────────────────────────────────────
FROM base AS deps

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# ─── Stage: Production ───────────────────────────────────────
FROM deps AS production

# Copy application code
COPY app/ ./app/

# Expose port (FastAPI chạy trên 8080)
EXPOSE 8080

# Health check nội bộ
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8080/v1/health')" || exit 1

# Run uvicorn
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
