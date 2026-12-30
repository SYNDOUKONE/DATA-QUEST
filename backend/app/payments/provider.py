from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class CheckoutSession:
    provider: str
    payment_id: str
    checkout_url: str


@dataclass
class PaymentStatus:
    provider: str
    payment_id: str
    status: str
    amount: int
    currency: str


class PaymentProviderError(Exception):
    pass


class PaymentProviderUnavailable(PaymentProviderError):
    pass


class PaymentProvider(ABC):
    @abstractmethod
    async def create_checkout(
        self,
        *,
        plan_slug: str,
        amount: int,
        currency: str,
        user_id: int,
        return_url: str,
    ) -> CheckoutSession:
        raise NotImplementedError

    @abstractmethod
    async def get_payment_status(self, payment_id: str) -> PaymentStatus:
        raise NotImplementedError


class UnconfiguredPaymentProvider(PaymentProvider):
    async def create_checkout(self, **kwargs) -> CheckoutSession:
        raise PaymentProviderUnavailable("Payment provider is not configured")

    async def get_payment_status(self, payment_id: str) -> PaymentStatus:
        raise PaymentProviderUnavailable("Payment provider is not configured")
