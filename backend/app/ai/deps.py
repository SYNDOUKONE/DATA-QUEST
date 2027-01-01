from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.ai.keys import resolve_api_key
from app.ai.mistral import MistralProvider
from app.ai.provider import AIProvider
from app.config import mistral_key_configured, settings
from app.database import get_db
from app.deps import get_current_user
from app.models import User


def request_mistral_key(request: Request) -> str | None:
    return request.headers.get("X-Mistral-API-Key")


def get_ai_provider(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> AIProvider:
    api_key, _ = resolve_api_key(db, current_user, request_mistral_key(request))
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
