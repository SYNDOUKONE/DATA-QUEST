from datetime import datetime

from pydantic import BaseModel, Field


class PlanRead(BaseModel):
    id: int
    slug: str
    name: str
    description: str
    price_amount: int
    currency: str
    billing_interval: str
    features: list[str]
    ai_daily_request_quota: int | None
    ai_daily_token_quota: int | None


class BillingEntry(BaseModel):
    id: int
    provider_payment_id: str
    status: str
    amount: int
    currency: str
    created_at: datetime


class SubscriptionStatus(BaseModel):
    plan: PlanRead
    status: str
    is_premium: bool
    current_period_end: datetime | None
    cancel_at_period_end: bool
    billing_history: list[BillingEntry]


class CheckoutRequest(BaseModel):
    plan_slug: str = Field(min_length=1, max_length=60)
    return_url: str = Field(min_length=1, max_length=500)


class CheckoutResponse(BaseModel):
    provider: str
    payment_id: str
    checkout_url: str


class SubscriptionActionResponse(BaseModel):
    status: str
    cancel_at_period_end: bool
    current_period_end: datetime | None
