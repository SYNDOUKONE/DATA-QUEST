import asyncio
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import select

from app.config import settings
from app.database import SessionLocal
from app.main import app
from app.models import User, UserSubscription
from app.payments.deps import get_payment_provider
from app.payments.provider import CheckoutSession, PaymentProvider, PaymentStatus
from app.subscription_service import handle_payment_notification
from tests.test_learning import auth_headers


class FakePaymentProvider(PaymentProvider):
    def __init__(self):
        self.status = "pending"
        self.amount = 0
        self.currency = "XOF"

    async def create_checkout(self, *, plan_slug, amount, currency, user_id, return_url):
        self.amount = amount
        self.currency = currency
        return CheckoutSession(
            provider="fake-payments",
            payment_id="pay_test_123",
            checkout_url="https://payments.example/checkout/pay_test_123",
        )

    async def get_payment_status(self, payment_id):
        return PaymentStatus(
            provider="fake-payments",
            payment_id=payment_id,
            status=self.status,
            amount=self.amount,
            currency=self.currency,
        )


@pytest.fixture
def payment_provider():
    provider = FakePaymentProvider()
    app.dependency_overrides[get_payment_provider] = lambda: provider
    yield provider
    app.dependency_overrides.clear()


def test_plans_and_free_status(client):
    headers = auth_headers(client)
    plans = client.get("/api/subscriptions/plans", headers=headers)
    assert plans.status_code == 200
    assert [plan["slug"] for plan in plans.json()] == ["free", "premium"]

    status = client.get("/api/subscriptions/status", headers=headers)
    assert status.status_code == 200
    assert status.json()["plan"]["slug"] == "free"
    assert status.json()["is_premium"] is False


def test_checkout_requires_configured_provider(client):
    headers = auth_headers(client)
    response = client.post(
        "/api/subscriptions/checkout",
        headers=headers,
        json={"plan_slug": "premium", "return_url": "http://localhost:3000/dashboard/premium"},
    )
    assert response.status_code == 503


def test_pending_checkout_does_not_grant_premium(client, payment_provider):
    headers = auth_headers(client)
    response = client.post(
        "/api/subscriptions/checkout",
        headers=headers,
        json={"plan_slug": "premium", "return_url": "http://localhost:3000/dashboard/premium"},
    )
    assert response.status_code == 200
    assert response.json()["checkout_url"].startswith("https://")

    status = client.get("/api/subscriptions/status", headers=headers)
    assert status.json()["is_premium"] is False
    assert status.json()["billing_history"][0]["status"] == "pending"


def test_verified_payment_activates_premium_and_expiration(client, payment_provider):
    headers = auth_headers(client)
    client.post(
        "/api/subscriptions/checkout",
        headers=headers,
        json={"plan_slug": "premium", "return_url": "http://localhost:3000/dashboard/premium"},
    )
    payment_provider.status = "succeeded"

    with SessionLocal() as db:
        subscription = asyncio.run(handle_payment_notification(db, "pay_test_123", payment_provider))
        assert subscription.status == "active"

    status = client.get("/api/subscriptions/status", headers=headers)
    assert status.json()["is_premium"] is True
    assert status.json()["plan"]["slug"] == "premium"

    usage = client.get("/api/ai/usage", headers=headers)
    assert usage.json()["daily_requests_limit"] == settings.premium_ai_daily_request_quota
    assert usage.json()["daily_tokens_limit"] == settings.premium_ai_daily_token_quota

    cancelled = client.post("/api/subscriptions/cancel", headers=headers)
    assert cancelled.json()["cancel_at_period_end"] is True

    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.email == "python@example.com"))
        subscription = db.scalar(select(UserSubscription).where(UserSubscription.user_id == user.id))
        subscription.current_period_end = datetime.now(timezone.utc) - timedelta(days=1)
        db.commit()

    expired = client.get("/api/subscriptions/status", headers=headers)
    assert expired.json()["is_premium"] is False
    assert expired.json()["plan"]["slug"] == "free"
