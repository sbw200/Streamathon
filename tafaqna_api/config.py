from functools import lru_cache
from base64 import b64encode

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

    groq_api_key: str | None = None
    groq_model: str = "qwen/qwen3-32b"
    groq_base_url: str = "https://api.groq.com/openai/v1"
    groq_temperature: float = 0.2

    stream_api_base_url: str = "https://stream-app-service.streampay.sa/api/v2"
    stream_api_key_base64: str | None = None
    stream_api_key: str | None = None
    stream_api_secret: str | None = None
    stream_success_redirect_url: str | None = None
    stream_failure_redirect_url: str | None = None

    extraction_system_prompt: str = (
        "You are Tafaqna, a billing extraction assistant for Saudi service merchants. "
        "Extract structured payment information from finalized Arabic or English "
        "agreements. Return valid JSON only. Do not include markdown fences. "
        "Do not invent prices, customer details, intervals, or billing terms. "
        "If a field is unclear, use null or include it in missing_fields. "
        "The output must match this shape exactly: "
        "{"
        '"customer":{"name":string|null,"phone":string|null,"email":string|null},'
        '"currency":string,'
        '"one_time_items":[{"name":string,"amount":number}],'
        '"recurring_items":[{"name":string,"amount":number,"interval_unit":"day|week|month|year"|null,"interval_count":number|null}],'
        '"installments_requested":boolean,'
        '"installment_candidate_amount":number|null,'
        '"quoted_total_amount":number|null,'
        '"confidence":number,'
        '"evidence":[string],'
        '"missing_fields":[string],'
        '"notes":string|null,'
        '"suggested_flow":"one_time|installments|recurring|split|needs_review"|null'
        "}"
    )

    @property
    def stream_auth_token(self) -> str | None:
        if self.stream_api_key_base64:
            return self.stream_api_key_base64
        if self.stream_api_key and self.stream_api_secret:
            raw = f"{self.stream_api_key}:{self.stream_api_secret}".encode("utf-8")
            return b64encode(raw).decode("utf-8")
        return None

    @property
    def stream_configured(self) -> bool:
        return bool(self.stream_auth_token)


@lru_cache
def get_settings() -> Settings:
    return Settings()
