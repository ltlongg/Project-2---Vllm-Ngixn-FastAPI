"""
Custom Exceptions — dùng cho toàn bộ API Wrapper.
Giúp phân biệt rõ lỗi từ vLLM vs lỗi logic nội bộ.
"""


class VllmBaseError(Exception):
    """Base exception cho mọi lỗi liên quan tới vLLM."""

    def __init__(self, message: str = "vLLM error", detail: str | None = None):
        self.message = message
        self.detail = detail
        super().__init__(self.message)


class VllmConnectionError(VllmBaseError):
    """Không kết nối được tới vLLM server (Colab/Ngrok down)."""

    def __init__(self, detail: str | None = None):
        super().__init__(
            message="Cannot connect to vLLM server. Check if Colab is still running.",
            detail=detail,
        )


class VllmTimeoutError(VllmBaseError):
    """vLLM server không phản hồi trong thời gian cho phép."""

    def __init__(self, timeout: float = 30.0, detail: str | None = None):
        super().__init__(
            message=f"vLLM server timed out after {timeout}s",
            detail=detail,
        )


class VllmInferenceError(VllmBaseError):
    """vLLM trả về lỗi trong quá trình inference."""

    def __init__(self, status_code: int, detail: str | None = None):
        super().__init__(
            message=f"vLLM inference error (HTTP {status_code})",
            detail=detail,
        )


class InputValidationError(Exception):
    """Input từ user không hợp lệ sau khi tiền xử lý."""

    def __init__(self, message: str = "Invalid input"):
        self.message = message
        super().__init__(self.message)
