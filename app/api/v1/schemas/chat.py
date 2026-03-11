"""
Chat Completion Schemas — theo chuẩn OpenAI API format.
Giúp validate input/output giữa Client ↔ Wrapper ↔ vLLM.
"""
from __future__ import annotations
from typing import Optional
from pydantic import BaseModel, Field


# ─── Request Models ───────────────────────────────────────────

class ChatMessage(BaseModel):
    """Một message trong conversation."""
    role: str = Field(..., description="Role: system | user | assistant")
    content: str = Field(..., description="Nội dung message")


class ChatCompletionRequest(BaseModel):
    """Request body cho POST /v1/chat/completions."""
    model: Optional[str] = Field(
        default=None,
        description="Model name (nếu bỏ trống sẽ dùng default từ config)"
    )
    messages: list[ChatMessage] = Field(
        ..., min_length=1, description="Danh sách messages (ít nhất 1)"
    )
    max_tokens: Optional[int] = Field(
        default=None, ge=1, le=4096,
        description="Số token tối đa cho response"
    )
    temperature: Optional[float] = Field(
        default=None, ge=0.0, le=2.0,
        description="Sampling temperature"
    )
    stream: bool = Field(
        default=False,
        description="Streaming response (chưa hỗ trợ trong wrapper)"
    )


# ─── Response Models ──────────────────────────────────────────

class ChatChoiceMessage(BaseModel):
    role: str
    content: str


class ChatChoice(BaseModel):
    index: int
    message: ChatChoiceMessage
    finish_reason: Optional[str] = None


class UsageInfo(BaseModel):
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


class ChatCompletionResponse(BaseModel):
    """Response body theo chuẩn OpenAI."""
    id: str = ""
    object: str = "chat.completion"
    model: str = ""
    choices: list[ChatChoice] = []
    usage: Optional[UsageInfo] = None

    # === Wrapper thêm metadata ===
    wrapper_metadata: Optional[dict] = Field(
        default=None,
        description="Metadata bổ sung từ API Wrapper (latency, preprocessing info, ...)"
    )
