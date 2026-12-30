from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.ai.provider import AIQuotaExceeded
from app.ai.schemas import AIQuotaInfo
from app.config import settings
from app.models import AIUsage, User
from app.subscription_service import get_premium_plan


def get_quota_info(db: Session, user: User) -> AIQuotaInfo:
    now = datetime.now(timezone.utc)
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    one_minute_ago = now - timedelta(minutes=1)
    daily_requests = db.scalar(
        select(func.count(AIUsage.id)).where(AIUsage.user_id == user.id, AIUsage.created_at >= today)
    ) or 0
    daily_tokens = db.scalar(
        select(func.coalesce(func.sum(AIUsage.total_tokens), 0)).where(
            AIUsage.user_id == user.id,
            AIUsage.created_at >= today,
        )
    ) or 0
    per_minute_requests = db.scalar(
        select(func.count(AIUsage.id)).where(AIUsage.user_id == user.id, AIUsage.created_at >= one_minute_ago)
    ) or 0
    premium_plan = get_premium_plan(db, user)
    daily_request_limit = (
        premium_plan.ai_daily_request_quota
        if premium_plan is not None and premium_plan.ai_daily_request_quota is not None
        else settings.ai_daily_request_quota
    )
    daily_token_limit = (
        premium_plan.ai_daily_token_quota
        if premium_plan is not None and premium_plan.ai_daily_token_quota is not None
        else settings.ai_daily_token_quota
    )
    return AIQuotaInfo(
        daily_requests_used=daily_requests,
        daily_requests_limit=daily_request_limit,
        daily_tokens_used=int(daily_tokens),
        daily_tokens_limit=daily_token_limit,
        per_minute_requests_used=per_minute_requests,
        per_minute_requests_limit=settings.ai_per_minute_request_quota,
    )


def ensure_quota(db: Session, user: User) -> AIQuotaInfo:
    info = get_quota_info(db, user)
    if (
        info.daily_requests_used >= info.daily_requests_limit
        or info.per_minute_requests_used >= info.per_minute_requests_limit
        or info.daily_tokens_used >= info.daily_tokens_limit
    ):
        raise AIQuotaExceeded("AI usage quota exceeded")
    return info


def request_max_tokens(db: Session, user: User) -> int:
    info = ensure_quota(db, user)
    remaining_tokens = info.daily_tokens_limit - info.daily_tokens_used
    return max(1, min(settings.ai_max_tokens, remaining_tokens))
