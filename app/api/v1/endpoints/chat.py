"""
Chat Completion Endpoint — POST /v1/chat/completions
Nhận request từ Client → Tiền xử lý → Gọi vLLM → Hậu xử lý → Trả kết quả.
"""
from fastapi import APIRouter, Depends, HTTPException

from app.api.dependencies import get_vllm_service
from app.api.v1.schemas.chat import ChatCompletionRequest, ChatCompletionResponse
from app.domains.vllm_service import VllmService
from app.core.exceptions import (
    VllmConnectionError,
    VllmTimeoutError,
    VllmInferenceError,
)

router = APIRouter()


@router.post(
    "/chat/completions",
    response_model=ChatCompletionResponse,
    summary="Chat Completion (proxy to vLLM)",
    description="Nhận messages từ client, forward tới vLLM server, trả về kết quả.",
)
async def chat_completions(
    request: ChatCompletionRequest,
    vllm: VllmService = Depends(get_vllm_service),
):
    """
    Flow: Client → Wrapper (validate + preprocess) → vLLM → Wrapper (postprocess) → Client
    """
    # Validate: ít nhất phải có 1 message có content
    has_content = any(msg.content.strip() for msg in request.messages)
    if not has_content:
        raise HTTPException(
            status_code=400,
            detail="Messages phải có ít nhất 1 message có nội dung.",
        )

    # Build payload theo OpenAI format
    payload = {
        "model": request.model,
        "messages": [m.model_dump() for m in request.messages],
        "max_tokens": request.max_tokens,
        "temperature": request.temperature,
        "stream": False,  # Wrapper chưa hỗ trợ streaming
    }

    try:
        result = await vllm.chat_completion(payload)
        return result
    except VllmConnectionError as e:
        raise HTTPException(
            status_code=503,
            detail=f"vLLM unavailable: {e.message}. {e.detail or ''}",
        )
    except VllmTimeoutError as e:
        raise HTTPException(
            status_code=504,
            detail=f"vLLM timeout: {e.message}",
        )
    except VllmInferenceError as e:
        raise HTTPException(
            status_code=502,
            detail=f"vLLM error: {e.message}. {e.detail or ''}",
        )
