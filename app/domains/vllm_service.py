"""
vLLM Service — Async client gọi tới vLLM server.
Chịu trách nhiệm:
  - Kết nối httpx tới vLLM (qua Ngrok URL)
  - Tiền xử lý input
  - Hậu xử lý output
  - Xử lý timeout / fallback
"""
import time
from typing import Any
import httpx

from app.core.config import settings
from app.core.logging import get_logger
from app.core.exceptions import (
    VllmConnectionError,
    VllmTimeoutError,
    VllmInferenceError,
)

logger = get_logger("vllm_service")


class VllmService:
    """Async HTTP client gọi vLLM OpenAI-compatible API."""

    def __init__(self) -> None:
        self.base_url = settings.VLLM_URL
        self.model = settings.VLLM_MODEL
        self.timeout = settings.VLLM_TIMEOUT
        self.client: httpx.AsyncClient | None = None

    async def start(self) -> None:
        """Khởi tạo httpx client khi app startup."""
        self.client = httpx.AsyncClient(
            base_url=self.base_url,
            timeout=httpx.Timeout(self.timeout, connect=10.0),
            headers={
                "Content-Type": "application/json",
                # Bỏ qua trang cảnh báo Ngrok free tier
                "ngrok-skip-browser-warning": "true",
            },
        )
        logger.info("vllm_client_started", base_url=self.base_url, model=self.model)

    async def stop(self) -> None:
        """Đóng httpx client khi app shutdown."""
        if self.client:
            await self.client.aclose()
            logger.info("vllm_client_stopped")

    # ─── HEALTH CHECK ─────────────────────────────────────────

    async def health_check(self) -> dict[str, Any]:
        """
        Deep health check — gọi GET /v1/models để kiểm tra vLLM có sống không.
        Returns dict với status info.
        """
        try:
            resp = await self.client.get("/v1/models")
            resp.raise_for_status()
            data = resp.json()
            models = [m["id"] for m in data.get("data", [])]
            return {
                "status": "healthy",
                "vllm_status": "connected",
                "model_loaded": models[0] if models else None,
                "vllm_url": self.base_url,
            }
        except httpx.ConnectError:
            return {
                "status": "unhealthy",
                "vllm_status": "disconnected",
                "model_loaded": None,
                "vllm_url": self.base_url,
                "detail": "Cannot connect to vLLM. Is Colab still running?",
            }
        except httpx.TimeoutException:
            return {
                "status": "degraded",
                "vllm_status": "timeout",
                "model_loaded": None,
                "vllm_url": self.base_url,
                "detail": f"vLLM timed out after {self.timeout}s",
            }
        except Exception as e:
            return {
                "status": "unhealthy",
                "vllm_status": "error",
                "model_loaded": None,
                "vllm_url": self.base_url,
                "detail": str(e),
            }

    # ─── CHAT COMPLETION ──────────────────────────────────────

    async def chat_completion(self, payload: dict[str, Any]) -> dict[str, Any]:
        """
        Proxy request tới vLLM /v1/chat/completions.
        Bao gồm: tiền xử lý → gọi vLLM → hậu xử lý → log.
        """
        start_time = time.time()

        # --- 1. TIỀN XỬ LÝ (Pre-processing) ---
        # Đảm bảo model name đúng
        if not payload.get("model"):
            payload["model"] = self.model

        # Set defaults nếu client không truyền
        if payload.get("max_tokens") is None:
            payload["max_tokens"] = settings.DEFAULT_MAX_TOKENS
        if payload.get("temperature") is None:
            payload["temperature"] = settings.DEFAULT_TEMPERATURE

        # Clean nội dung messages (strip whitespace)
        for msg in payload.get("messages", []):
            if isinstance(msg.get("content"), str):
                msg["content"] = msg["content"].strip()

        logger.info(
            "vllm_request_start",
            model=payload["model"],
            num_messages=len(payload.get("messages", [])),
            max_tokens=payload.get("max_tokens"),
        )

        # --- 2. GỌI vLLM ---
        try:
            resp = await self.client.post("/v1/chat/completions", json=payload)
            resp.raise_for_status()
            result = resp.json()
        except httpx.ConnectError as e:
            logger.error("vllm_connection_error", error=str(e))
            raise VllmConnectionError(detail=str(e))
        except httpx.TimeoutException as e:
            logger.error("vllm_timeout", timeout=self.timeout, error=str(e))
            raise VllmTimeoutError(timeout=self.timeout, detail=str(e))
        except httpx.HTTPStatusError as e:
            logger.error(
                "vllm_http_error",
                status_code=e.response.status_code,
                body=e.response.text[:500],
            )
            raise VllmInferenceError(
                status_code=e.response.status_code,
                detail=e.response.text[:500],
            )

        # --- 3. HẬU XỬ LÝ (Post-processing) ---
        elapsed_ms = round((time.time() - start_time) * 1000, 2)

        # Thêm metadata của wrapper vào response
        usage = result.get("usage", {})
        result["wrapper_metadata"] = {
            "response_time_ms": elapsed_ms,
            "vllm_url": self.base_url,
            "prompt_tokens": usage.get("prompt_tokens", 0),
            "completion_tokens": usage.get("completion_tokens", 0),
        }

        logger.info(
            "vllm_request_complete",
            response_time_ms=elapsed_ms,
            prompt_tokens=usage.get("prompt_tokens", 0),
            completion_tokens=usage.get("completion_tokens", 0),
            finish_reason=result.get("choices", [{}])[0].get("finish_reason"),
        )

        return result

    # ─── LIST MODELS ──────────────────────────────────────────

    async def list_models(self) -> dict[str, Any]:
        """Proxy GET /v1/models từ vLLM."""
        try:
            resp = await self.client.get("/v1/models")
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            logger.error("vllm_list_models_error", error=str(e))
            raise VllmConnectionError(detail=str(e))


# Singleton instance
vllm_service = VllmService()
