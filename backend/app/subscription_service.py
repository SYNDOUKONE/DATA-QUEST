from datetime import datetime, timedelta, timezone
from urllib.parse import urlparse

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.payments.provider import CheckoutSession, PaymentProvider
from app.subscription_schemas import (
    BillingEntry,
    CheckoutResponse,
    PlanRead,
    SubscriptionActionResponse,
    SubscriptionStatus,
)
from app.models import Payment, SubscriptionPlan, User, UserSubscription


def plan_read(plan: SubscriptionPlan) -> PlanRead:
    return PlanRead(
        id=plan.id,
        slug=plan.slug,
        name=plan.name,
        description=plan.description,
        price_amount=plan.price_amount,
        currency=plan.currency,
        billing_interval=plan.billing_interval,
        features=plan.features,
        ai_daily_request_quota=plan.ai_daily_request_quota,
        ai_daily_token_quota=plan.ai_daily_token_quota,
    )


def list_plans(db: Session) -> list[PlanRead]:
    plans = db.scalars(select(SubscriptionPlan).where(SubscriptionPlan.is_active.is_(True)).order_by(SubscriptionPlan.position)).all()
    return [plan_read(plan) for plan in plans]


def as_utc(value: datetime) -> datetime:
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value


def get_active_subscription(db: Session, user: User) -> UserSubscription | None:
    subscription = db.scalar(
        select(UserSubscription)
        .where(UserSubscription.user_id == user.id, UserSubscription.status == "active")
        .order_by(UserSubscription.created_at.desc())
    )
    if subscription is None:
        return None
    if as_utc(subscription.current_period_end) <= datetime.now(timezone.utc):
        subscription.status = "expired"
        db.commit()
        return None
    return subscription


def get_premium_plan(db: Session, user: User) -> SubscriptionPlan | None:
    subscription = get_active_subscription(db, user)
    if subscription is None or subscription.plan.slug != "premium":
        return None
    return subscription.plan


def get_free_plan(db: Session) -> SubscriptionPlan:
    plan = db.scalar(select(SubscriptionPlan).where(SubscriptionPlan.slug == "free"))
    if plan is None:
        raise LookupError("Free plan is not seeded")
    return plan


def get_subscription_status(db: Session, user: User) -> SubscriptionStatus:
    subscription = get_active_subscription(db, user)
    plan = subscription.plan if subscription is not None else get_free_plan(db)
    payments = db.scalars(
        select(Payment).where(Payment.user_id == user.id).order_by(Payment.created_at.desc())
    ).all()
    return SubscriptionStatus(
        plan=plan_read(plan),
        status=subscription.status if subscription is not None else "free",
        is_premium=subscription is not None and plan.slug == "premium",
        current_period_end=subscription.current_period_end if subscription is not None else None,
        cancel_at_period_end=subscription.cancel_at_period_end if subscription is not None else False,
        billing_history=[
            BillingEntry(
                id=payment.id,
                provider_payment_id=payment.provider_payment_id,
                status=payment.status,
                amount=payment.amount,
                currency=payment.currency,
                created_at=payment.created_at,
            )
            for payment in payments
        ],
    )


def validate_return_url(return_url: str) -> None:
    parsed = urlparse(return_url)
    allowed = {urlparse(origin).netloc for origin in settings.cors_origins_list}
    if parsed.scheme not in {"http", "https"} or parsed.netloc not in allowed:
        raise ValueError("Invalid return URL")


async def create_checkout(
    db: Session,
    user: User,
    plan_slug: str,
    return_url: str,
    provider: PaymentProvider,
) -> CheckoutResponse:
    validate_return_url(return_url)
    plan = db.scalar(select(SubscriptionPlan).where(SubscriptionPlan.slug == plan_slug, SubscriptionPlan.is_active.is_(True)))
    if plan is None or plan.slug == "free":
        raise LookupError("Premium plan not found")

    session: CheckoutSession = await provider.create_checkout(
        plan_slug=plan.slug,
        amount=plan.price_amount,
        currency=plan.currency,
        user_id=user.id,
        return_url=return_url,
    )
    db.add(
        Payment(
            user_id=user.id,
            plan_id=plan.id,
            provider=session.provider,
            provider_payment_id=session.payment_id,
            status="pending",
            amount=plan.price_amount,
            currency=plan.currency,
        )
    )
    db.commit()
    return CheckoutResponse(
        provider=session.provider,
        payment_id=session.payment_id,
        checkout_url=session.checkout_url,
    )


async def handle_payment_notification(
    db: Session,
    payment_id: str,
    provider: PaymentProvider,
) -> UserSubscription | None:
    payment = db.scalar(select(Payment).where(Payment.provider_payment_id == payment_id))
    if payment is None:
        return None
    status = await provider.get_payment_status(payment_id)
    payment.status = status.status
    payment.amount = status.amount
    payment.currency = status.currency
    if status.status != "succeeded":
        db.commit()
        return None

    existing_subscription = db.scalar(
        select(UserSubscription).where(UserSubscription.id == payment.subscription_id)
    ) if payment.subscription_id is not None else None
    if existing_subscription is not None:
        db.commit()
        return existing_subscription

    previous = get_active_subscription(db, user=payment.user)
    if previous is not None:
        previous.status = "replaced"
    now = datetime.now(timezone.utc)
    plan = payment.plan
    period_end = now + (timedelta(days=30) if plan.billing_interval == "month" else timedelta(days=365))
    subscription = UserSubscription(
        user_id=payment.user_id,
        plan_id=plan.id,
        status="active",
        current_period_start=now,
        current_period_end=period_end,
        cancel_at_period_end=False,
    )
    db.add(subscription)
    db.flush()
    payment.subscription_id = subscription.id
    db.commit()
    return subscription


def cancel_subscription(db: Session, user: User) -> SubscriptionActionResponse | None:
    subscription = get_active_subscription(db, user)
    if subscription is None:
        return None
    subscription.cancel_at_period_end = True
    db.commit()
    return SubscriptionActionResponse(
        status=subscription.status,
        cancel_at_period_end=subscription.cancel_at_period_end,
        current_period_end=subscription.current_period_end,
    )


def resume_subscription(db: Session, user: User) -> SubscriptionActionResponse | None:
    subscription = get_active_subscription(db, user)
    if subscription is None:
        return None
    subscription.cancel_at_period_end = False
    db.commit()
    return SubscriptionActionResponse(
        status=subscription.status,
        cancel_at_period_end=subscription.cancel_at_period_end,
        current_period_end=subscription.current_period_end,
    )
