# 📋 RUNBOOK — Vận hành SLM Hosting

## 1. Quy trình khởi động

```bash
# 1. Chạy vLLM trên Colab (xem README.md Bước 1)
# 2. Copy URL Ngrok → .env
# 3. Khởi động Docker
docker compose -f docker/docker-compose.yml up --build -d

# 4. Kiểm tra health
curl http://localhost/v1/health
```

## 2. Troubleshooting

| Triệu chứng | Nguyên nhân | Cách fix |
|---|---|---|
| Health trả về `unhealthy` | Colab đã timeout / Ngrok hết hạn | Restart Colab, lấy URL mới, sửa `.env`, restart Docker |
| HTTP 504 Gateway Timeout | vLLM đang load model | Đợi 1-2 phút rồi thử lại |
| HTTP 429 Too Many Requests | Nginx rate limit | Giảm tần suất request (max 10r/s) |
| Docker build fail | Thiếu dependency | Kiểm tra `requirements.txt` |

## 3. Cập nhật Ngrok URL

Mỗi lần restart Colab, Ngrok URL sẽ thay đổi:
```bash
# 1. Sửa .env
# VLLM_URL=https://new-url.ngrok-free.app

# 2. Restart container
docker compose -f docker/docker-compose.yml restart api
```

## 4. Xem logs

```bash
# Structured JSON logs từ API Wrapper
docker compose -f docker/docker-compose.yml logs -f api

# Nginx access logs
docker compose -f docker/docker-compose.yml logs -f nginx
```

## 5. Bảng sai lầm đã tránh (AVOIDANCE TABLE)

| # | Sai lầm | Đã tránh? | Bằng chứng |
|---|---------|-----------|------------|
| 1 | Gọi thẳng vLLM không qua Wrapper | ✅ | Có API Wrapper (FastAPI) đứng giữa |
| 2 | Không có health check | ✅ | `GET /v1/health` — deep check vLLM |
| 3 | Không có rate limiting | ✅ | Nginx `limit_req 10r/s` — trả 429 khi quá |
| 4 | Không log / không tracing | ✅ | structlog JSON: latency, tokens, model |
| 5 | Không Docker — chạy thẳng trên host | ✅ | Docker Compose: API + Nginx |
| 6 | Không có restart khi crash | ✅ | `restart: always` trong docker-compose.yml |
| 7 | Không có timeout xử lý | ✅ | httpx timeout 30s + Nginx proxy_read_timeout 60s |
| 8 | Không validate input | ✅ | Pydantic schemas validate toàn bộ request |
