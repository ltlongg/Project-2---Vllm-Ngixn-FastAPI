"""
Health & Models Endpoints.
  GET /v1/health — Deep health check (vLLM có sống không?)
  GET /v1/models — Proxy danh sách models từ vLLM
"""
from fastapi import APIRouter, Depends, HTTPException

from app.api.dependencies import get_vllm_service
from app.api.v1.schemas.health import HealthResponse
from app.domains.vllm_service import VllmService
from app.core.exceptions import VllmConnectionError

router = APIRouter()


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Deep Health Check",
    description="Kiểm tra kết nối tới vLLM server và trạng thái model.",
)
async def health_check(
    vllm: VllmService = Depends(get_vllm_service),
):
    """
    Trả về:
    - healthy: vLLM đang chạy, model loaded
    - degraded: vLLM chậm (timeout)
    - unhealthy: Không kết nối được (Colab down / Ngrok expired)
    """
    result = await vllm.health_check()
    return HealthResponse(**result)


@router.get(
    "/models",
    summary="List Models",
    description="Proxy danh sách model đang serve trên vLLM.",
)
async def list_models(
    vllm: VllmService = Depends(get_vllm_service),
):
    try:
        return await vllm.list_models()
    except VllmConnectionError as e:
        raise HTTPException(
            status_code=503,
            detail=f"Cannot reach vLLM: {e.message}",
        )
