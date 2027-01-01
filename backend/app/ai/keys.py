from cryptography.fernet import Fernet, InvalidToken
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.provider import AIProviderUnavailable
from app.config import mistral_key_configured, settings
from app.models import User, UserAIKey


def encryption_key_configured() -> bool:
    value = settings.ai_key_encryption_key
    return bool(value and not value.startswith("replace-with-"))


def _fernet() -> Fernet:
    if not encryption_key_configured():
        raise AIProviderUnavailable("AI key encryption is not configured")
    try:
        return Fernet(settings.ai_key_encryption_key.encode())
    except (AttributeError, TypeError, ValueError) as error:
        raise AIProviderUnavailable("AI key encryption is not configured") from error


def encrypt_api_key(api_key: str) -> str:
    if not mistral_key_configured(api_key):
        raise ValueError("Invalid API key")
    return _fernet().encrypt(api_key.encode("utf-8")).decode("ascii")


def decrypt_api_key(encrypted_key: str) -> str:
    try:
        return _fernet().decrypt(encrypted_key.encode("ascii")).decode("utf-8")
    except (InvalidToken, UnicodeDecodeError, ValueError, TypeError) as error:
        raise AIProviderUnavailable("AI key is unavailable") from error


def account_key_record(db: Session, user: User) -> UserAIKey | None:
    return db.scalar(select(UserAIKey).where(UserAIKey.user_id == user.id))


def resolve_api_key(db: Session, user: User, request_key: str | None = None) -> tuple[str | None, str]:
    if request_key is not None:
        if mistral_key_configured(request_key):
            return request_key, "request"
        return None, "request"
    if mistral_key_configured(settings.mistral_api_key):
        return settings.mistral_api_key, "server"
    record = account_key_record(db, user)
    if record is None:
        return None, "none"
    try:
        api_key = decrypt_api_key(record.encrypted_key)
    except AIProviderUnavailable:
        return None, "account"
    if not mistral_key_configured(api_key):
        return None, "account"
    return api_key, "account"


def account_key_status(
    db: Session,
    user: User,
    request_key: str | None = None,
) -> tuple[bool, str, UserAIKey | None]:
    if request_key is not None:
        return mistral_key_configured(request_key), "request", None
    if mistral_key_configured(settings.mistral_api_key):
        return True, "server", None
    record = account_key_record(db, user)
    if record is None:
        return False, "none", None
    try:
        api_key = decrypt_api_key(record.encrypted_key)
    except AIProviderUnavailable:
        return False, "account", record
    return mistral_key_configured(api_key), "account", record
