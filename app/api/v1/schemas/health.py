"""
Health Check Schemas.
"""
from pydantic import BaseModel
from typing import Optional


class HealthResponse(BaseModel):
    """Response cho GET /v1/health."""
    status: str  # "healthy" | "degraded" | "unhealthy"
    vllm_status: str  # "connected" | "disconnected"
    vllm_url: str
    model_loaded: Optional[str] = None
    detail: Optional[str] = None
