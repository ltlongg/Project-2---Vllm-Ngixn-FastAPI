"""
FastAPI Application Entry Point.
  - Lifespan: khởi tạo / đóng httpx client cho vLLM
  - Mount router v1
  - Global exception handlers
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.logging import setup_logging, get_logger
from app.core.exceptions import VllmBaseError
from app.domains.vllm_service import vllm_service
from app.api.v1.router import router as v1_router


logger = get_logger("main")


# ─── Lifespan ─────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: init logger + vLLM client. Shutdown: close client."""
    setup_logging()
    logger.info(
        "app_starting",
        app=settings.APP_NAME,
        version=settings.APP_VERSION,
        vllm_url=settings.VLLM_URL,
        model=settings.VLLM_MODEL,
    )
    await vllm_service.start()
    yield
    await vllm_service.stop()
    logger.info("app_stopped")


# ─── App Factory ──────────────────────────────────────────────

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "API Wrapper trung gian giữa Client và vLLM Server. "
        "Xử lý validation, tiền/hậu xử lý, logging, health check."
    ),
    lifespan=lifespan,
)


# ─── Global Exception Handlers ───────────────────────────────

@app.exception_handler(VllmBaseError)
async def vllm_error_handler(request: Request, exc: VllmBaseError):
    """Bắt mọi lỗi vLLM và trả JSON chuẩn."""
    logger.error("vllm_error", message=exc.message, detail=exc.detail)
    return JSONResponse(
        status_code=502,
        content={
            "error": {
                "type": type(exc).__name__,
                "message": exc.message,
                "detail": exc.detail,
            }
        },
    )


# ─── Mount Routes ────────────────────────────────────────────

app.include_router(v1_router)


# ─── Root ─────────────────────────────────────────────────────

@app.get("/", tags=["Root"])
async def root():
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "health": "/v1/health",
    }
