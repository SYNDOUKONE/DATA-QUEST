from fastapi import HTTPException, Request, status

from app.ai.mistral import MistralProvider
from app.ai.provider import AIProvider
from app.config import mistral_key_configured, settings


def request_mistral_key(request: Request) -> str | None:
    return request.headers.get("X-Mistral-API-Key")


def get_ai_provider(request: Request) -> AIProvider:
    api_key = request_mistral_key(request)
    if not mistral_key_configured(api_key):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI provider is not configured or unavailable",
        )
    return MistralProvider(
        api_key=api_key,
        base_url=settings.mistral_api_base_url,
        default_model=settings.mistral_model,
    )
