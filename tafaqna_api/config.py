from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="TAFAQNA_",
        extra="ignore",
    )

    app_env: str = "local"
    project_name: str = "tafaqna-api"
    host: str = "0.0.0.0"
    port: int = 8000

    waha_base_url: str = "http://localhost:3000"
    waha_session: str = "default"
    waha_api_key: str | None = None

    groq_api_key: str | None = None
    groq_model: str = "qwen/qwen3-32b"
    groq_base_url: str = "https://api.groq.com/openai/v1"
    groq_temperature: float = 0.2

    auto_reply_with_agent: bool = False
    system_prompt: str = (
        "You are Tafaqna, a helpful Arabic and English WhatsApp assistant that "
        "extracts customer details, asks concise follow-up questions when data "
        "is missing, and prepares clean inputs for invoice-link creation tools."
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
