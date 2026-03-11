"""
FastAPI Dependencies — inject vào các endpoint.
"""
from app.domains.vllm_service import vllm_service, VllmService
from app.core.logging import get_logger
import structlog


def get_vllm_service() -> VllmService:
    """Dependency: trả về VllmService singleton."""
    return vllm_service


def get_logger_dep() -> structlog.stdlib.BoundLogger:
    """Dependency: trả về structured logger."""
    return get_logger("endpoint")
