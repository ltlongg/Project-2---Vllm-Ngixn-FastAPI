"""
Pydantic Settings — Cấu hình tập trung cho API Wrapper.
Đọc biến môi trường từ .env file (hoặc system env).
"""
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # === vLLM Connection ===
    VLLM_URL: str = Field(
        default="http://localhost:8000",
        description="Base URL of vLLM server (Ngrok URL khi dùng Colab)"
    )
    VLLM_MODEL: str = Field(
        default="Qwen/Qwen2.5-1.5B-Instruct-AWQ",
        description="Model name đang serve trên vLLM"
    )
    VLLM_TIMEOUT: float = Field(
        default=30.0,
        description="Timeout (seconds) cho mỗi request tới vLLM"
    )

    # === API Wrapper ===
    APP_NAME: str = "SLM Hosting API Wrapper"
    APP_VERSION: str = "1.0.0"
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8080
    LOG_LEVEL: str = Field(default="INFO", description="Logging level")
    DEBUG: bool = False

    # === Default Generation Params ===
    DEFAULT_MAX_TOKENS: int = 256
    DEFAULT_TEMPERATURE: float = 0.7

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": True,
    }


# Singleton instance
settings = Settings()
