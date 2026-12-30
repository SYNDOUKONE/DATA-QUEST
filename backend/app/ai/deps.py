from app.ai.mistral import MistralProvider
from app.ai.provider import AIProvider
from app.config import settings


def get_ai_provider() -> AIProvider:
    return MistralProvider(
        api_key=settings.mistral_api_key,
        base_url=settings.mistral_api_base_url,
        default_model=settings.mistral_model,
    )
