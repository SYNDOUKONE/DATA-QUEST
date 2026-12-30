from app.config import settings
from app.payments.http import HTTPPaymentProvider
from app.payments.provider import PaymentProvider, UnconfiguredPaymentProvider


def get_payment_provider() -> PaymentProvider:
    if settings.payment_api_base_url and settings.payment_api_key:
        return HTTPPaymentProvider(
            base_url=settings.payment_api_base_url,
            api_key=settings.payment_api_key,
            provider_name=settings.payment_provider_name,
        )
    return UnconfiguredPaymentProvider()
