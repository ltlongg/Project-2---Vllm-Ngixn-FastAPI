"""
Structured JSON Logger — sử dụng structlog.
Output log dạng JSON để dễ grep, parse, đưa vào ELK/Loki.
"""
import logging
import sys
import structlog
from app.core.config import settings


def setup_logging() -> None:
    """Cấu hình structlog + stdlib logging cho toàn bộ app."""

    # Root logger level
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
    )

    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.stdlib.add_log_level,
            structlog.stdlib.add_logger_name,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.stdlib.BoundLogger,
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )


def get_logger(name: str = "api_wrapper") -> structlog.stdlib.BoundLogger:
    """Trả về một structured logger instance."""
    return structlog.get_logger(name)
