from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import subscription_service
from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.payments.deps import get_payment_provider
from app.payments.provider import PaymentProvider, PaymentProviderError, PaymentProviderUnavailable
from app.subscription_schemas import (
    CheckoutRequest,
    CheckoutResponse,
    PlanRead,
    SubscriptionActionResponse,
    SubscriptionStatus,
)

router = APIRouter(prefix="/subscriptions", tags=["subscriptions"])


@router.get("/plans", response_model=list[PlanRead])
def read_plans(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return subscription_service.list_plans(db)


@router.get("/status", response_model=SubscriptionStatus)
def read_subscription_status(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return subscription_service.get_subscription_status(db, current_user)


@router.post("/checkout", response_model=CheckoutResponse)
async def create_checkout(
    payload: CheckoutRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    provider: PaymentProvider = Depends(get_payment_provider),
):
    try:
        return await subscription_service.create_checkout(
            db,
            current_user,
            payload.plan_slug,
            payload.return_url,
            provider,
        )
    except LookupError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Premium plan not found")
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid return URL")
    except PaymentProviderUnavailable:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Payment provider is not configured")
    except PaymentProviderError:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Payment provider error")


@router.post("/cancel", response_model=SubscriptionActionResponse)
def cancel_subscription(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    result = subscription_service.cancel_subscription(db, current_user)
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Active subscription not found")
    return result


@router.post("/resume", response_model=SubscriptionActionResponse)
def resume_subscription(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    result = subscription_service.resume_subscription(db, current_user)
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Active subscription not found")
    return result
