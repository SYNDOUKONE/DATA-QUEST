from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.models import SubscriptionPlan


def seed_subscription_plans(db: Session) -> None:
    plans = [
        {
            "slug": "free",
            "name": "Free",
            "description": "Les fondamentaux pour apprendre et progresser gratuitement.",
            "price_amount": settings.free_plan_price_amount,
            "features": [
                "Parcours fondamentaux",
                "Quiz et exercices",
                "XP et badges",
                "AI Tutor limité",
            ],
            "ai_daily_request_quota": None,
            "ai_daily_token_quota": None,
            "position": 1,
        },
        {
            "slug": "premium",
            "name": "Premium",
            "description": "Plus de profondeur, de confort et de possibilités.",
            "price_amount": settings.premium_plan_price_amount,
            "features": [
                "Tous les parcours et cours spécialisés",
                "AI Tutor étendu",
                "Projets avancés",
                "Statistiques avancées",
                "Téléchargement hors ligne étendu",
            ],
            "ai_daily_request_quota": settings.premium_ai_daily_request_quota,
            "ai_daily_token_quota": settings.premium_ai_daily_token_quota,
            "position": 2,
        },
    ]
    for plan_data in plans:
        if db.scalar(select(SubscriptionPlan).where(SubscriptionPlan.slug == plan_data["slug"])) is not None:
            continue
        db.add(
            SubscriptionPlan(
                **plan_data,
                currency=settings.subscription_currency,
                billing_interval="month",
                is_active=True,
            )
        )
