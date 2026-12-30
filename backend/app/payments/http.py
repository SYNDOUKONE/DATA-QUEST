import httpx

from app.payments.provider import CheckoutSession, PaymentProvider, PaymentProviderError, PaymentProviderUnavailable, PaymentStatus


class HTTPPaymentProvider(PaymentProvider):
    def __init__(self, base_url: str, api_key: str, provider_name: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.provider_name = provider_name

    async def create_checkout(
        self,
        *,
        plan_slug: str,
        amount: int,
        currency: str,
        user_id: int,
        return_url: str,
    ) -> CheckoutSession:
        try:
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.post(
                    f"{self.base_url}/checkout",
                    headers={"Authorization": f"Bearer {self.api_key}"},
                    json={
                        "plan_slug": plan_slug,
                        "amount": amount,
                        "currency": currency,
                        "user_id": user_id,
                        "return_url": return_url,
                    },
                )
                response.raise_for_status()
                data = response.json()
                return CheckoutSession(
                    provider=self.provider_name,
                    payment_id=str(data["payment_id"]),
                    checkout_url=str(data["checkout_url"]),
                )
        except (httpx.HTTPError, KeyError, TypeError, ValueError) as error:
            raise PaymentProviderUnavailable("Payment provider checkout is unavailable") from error

    async def get_payment_status(self, payment_id: str) -> PaymentStatus:
        try:
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.get(
                    f"{self.base_url}/payments/{payment_id}",
                    headers={"Authorization": f"Bearer {self.api_key}"},
                )
                response.raise_for_status()
                data = response.json()
                return PaymentStatus(
                    provider=self.provider_name,
                    payment_id=str(data["payment_id"]),
                    status=str(data["status"]),
                    amount=int(data["amount"]),
                    currency=str(data["currency"]),
                )
        except (httpx.HTTPError, KeyError, TypeError, ValueError) as error:
            raise PaymentProviderError("Unable to verify payment status") from error
