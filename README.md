# 🚀 SLM Hosting — vLLM + API Wrapper + Docker

> **Challenge 1 — WeAction**: Deploy SLM lên Production với vLLM Hosting + FastAPI API Wrapper

## 📐 Kiến trúc

```
Client (Postman / curl / App)
        │
        ▼
┌─────────────────────┐
│   Nginx (:80)       │  ← Rate limit 10r/s
│   Reverse Proxy     │
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│   FastAPI (:8080)   │  ← API Wrapper (Docker)
│   Validate / Log /  │     Tiền xử lý / Hậu xử lý
│   Health Check      │
└─────────┬───────────┘
          │ HTTP (Ngrok URL)
          ▼
┌─────────────────────┐
│   vLLM Server       │  ← Google Colab (GPU: T4)
│   Qwen2.5-1.5B-AWQ  │     Expose qua Ngrok
└─────────────────────┘
```

## 🗂 Cấu trúc thư mục

```
├── app/                        # FastAPI Wrapper (Core app)
│   ├── main.py                 # App entry + lifespan
│   ├── api/
│   │   ├── dependencies.py     # Depends(vllm_service, logger)
│   │   └── v1/
│   │       ├── router.py       # APIRouter /v1
│   │       ├── endpoints/
│   │       │   ├── chat.py     # POST /v1/chat/completions
│   │       │   └── health.py   # GET /v1/health + /v1/models
│   │       └── schemas/
│   │           ├── chat.py     # ChatCompletionRequest/Response
│   │           └── health.py   # HealthResponse
│   ├── domains/
│   │   └── vllm_service.py     # Async httpx client → vLLM
│   └── core/
│       ├── config.py           # Pydantic Settings (.env)
│       ├── logging.py          # Structured JSON logger
│       └── exceptions.py       # VllmTimeoutError, etc.
├── nginx/
│   └── nginx.conf              # Rate limit + reverse proxy
├── docker/
│   ├── Dockerfile              # Multi-stage Python 3.11
│   └── docker-compose.yml      # API + Nginx
├── scripts/
│   └── download_model.sh       # Pre-download model
├── docs/
│   └── RUNBOOK.md              # Vận hành + sai lầm đã tránh
├── requirements.txt
├── .env.example
├── .dockerignore
├── .gitignore
└── README.md                   # ← Bạn đang đọc file này
```

## ⚡ Hướng dẫn chạy

### Bước 1: Chạy vLLM trên Google Colab

Mở Google Colab, chọn **Runtime → T4 GPU**, chạy:

```python
!pip install -q vllm pyngrok
import subprocess, time
from pyngrok import ngrok

ngrok.set_auth_token("YOUR_NGROK_TOKEN")
ngrok.kill()

subprocess.run("""
nohup python -m vllm.entrypoints.openai.api_server \
    --model Qwen/Qwen2.5-1.5B-Instruct-AWQ \
    --host 0.0.0.0 --port 8000 \
    --quantization awq --dtype half \
    --gpu-memory-utilization 0.5 \
    --max-model-len 512 \
    --trust-remote-code > vllm.log 2>&1 &
""", shell=True)

time.sleep(45)
url = ngrok.connect(8000).public_url
print(f"✅ NGROK URL: {url}")
```

Copy URL Ngrok (ví dụ: `https://abcd-1234.ngrok-free.app`)

### Bước 2: Cấu hình .env

```bash
cp .env.example .env
```

Mở `.env`, dán URL Ngrok vào:
```
VLLM_URL=https://abcd-1234.ngrok-free.app
```

### Bước 3: Chạy Docker Compose

```bash
docker compose -f docker/docker-compose.yml up --build -d
```

### Bước 4: Test

```bash
# Health check
curl http://localhost/v1/health

# Chat completion
curl -X POST http://localhost/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "system", "content": "Bạn là AI assistant hữu ích."},
      {"role": "user", "content": "Xin chào!"}
    ]
  }'

# Test rate limiting (spam 30 requests)
for i in $(seq 1 30); do curl -s -o /dev/null -w "%{http_code}\n" http://localhost/v1/health; done
```

### Xem log

```bash
docker compose -f docker/docker-compose.yml logs -f api
```

## 🛠 Tech Stack

| Component | Technology |
|-----------|-----------|
| LLM Engine | vLLM (Google Colab T4) |
| Model | Qwen/Qwen2.5-1.5B-Instruct-AWQ |
| API Wrapper | FastAPI + httpx (async) |
| Logging | structlog (JSON) |
| Reverse Proxy | Nginx (rate limiting) |
| Container | Docker + Docker Compose |
| Tunnel | Ngrok (Colab → Public URL) |

## 📋 API Endpoints

| Method | Path | Mô tả |
|--------|------|-------|
| GET | `/` | App info |
| GET | `/docs` | Swagger UI |
| GET | `/v1/health` | Deep health check (kiểm tra vLLM) |
| GET | `/v1/models` | List models đang serve |
| POST | `/v1/chat/completions` | Chat completion (proxy vLLM) |
