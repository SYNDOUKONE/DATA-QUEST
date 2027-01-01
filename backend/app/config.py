from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "DATA QUEST"
    api_version: str = "0.8.0"
    environment: str = "development"
    database_url: str = "postgresql+psycopg://dataquest:dataquest@localhost:5432/dataquest"

    @field_validator("database_url", mode="before")
    @classmethod
    def normalize_database_url(cls, value: str) -> str:
        if isinstance(value, str):
            if value.startswith("postgres://"):
                return value.replace("postgres://", "postgresql+psycopg://", 1)
            if value.startswith("postgresql://"):
                return value.replace("postgresql://", "postgresql+psycopg://", 1)
        return value
    redis_url: str = "redis://localhost:6379/0"
    redis_required: bool = False
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 10080
    cors_origins: str = "http://localhost:3000"
    mistral_api_key: str | None = None
    ai_key_encryption_key: str | None = None
    mistral_model: str = "mistral-small-latest"
    mistral_api_base_url: str = "https://api.mistral.ai/v1"
    ai_daily_request_quota: int = 20
    ai_daily_token_quota: int = 10000
    ai_per_minute_request_quota: int = 5
    ai_max_tokens: int = 800
    subscription_currency: str = "XOF"
    free_plan_price_amount: int = 0
    premium_plan_price_amount: int = 9900
    premium_ai_daily_request_quota: int = 100
    premium_ai_daily_token_quota: int = 50000
    payment_api_base_url: str | None = None
    payment_api_key: str | None = None
    payment_provider_name: str = "custom"
    bootstrap_super_admin_email: str | None = None
    google_client_id: str | None = None
    code_execution_enabled: bool = False
    code_execution_provider: str = "docker"
    code_execution_api_url: str = "https://emkc.org/api/v2/piston"
    code_execution_api_key: str | None = None
    code_execution_timeout_seconds: int = 5
    code_execution_max_chars: int = 4000
    certificate_base_url: str = "http://localhost:3000/certificates"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


def validate_production_settings() -> None:
    if settings.environment.lower() != "production":
        return
    if len(settings.jwt_secret_key) < 32 or settings.jwt_secret_key.lower() in {
        "replace-with-a-long-random-string",
        "test-only-secret",
        "test-secret",
        "changeme",
    }:
        raise RuntimeError("Production requires a long random JWT_SECRET_KEY")
    if "*" in settings.cors_origins_list:
        raise RuntimeError("Production CORS_ORIGINS must contain explicit origins")


def mistral_key_configured(api_key: str | None) -> bool:
    return bool(api_key and api_key != "replace-with-your-server-side-key")


settings = Settings()
