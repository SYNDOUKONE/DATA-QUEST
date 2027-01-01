from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.ai.deps import get_ai_provider, request_mistral_key
from app.ai.keys import account_key_status
from app.ai.provider import AIProvider, AIProviderError, AIProviderUnavailable, AIQuotaExceeded
from app.ai.quotas import get_quota_info
from app.ai.schemas import (
    AIQuotaInfo,
    ExerciseGenerationRequest,
    ExerciseGenerationResponse,
    HintResponse,
    TutorRequest,
    TutorResponse,
)
from app.ai.service import AITutorService
from app.config import settings
from app.database import get_db
from app.deps import get_current_user, require_content_manager
from app.i18n import language_for
from app.models import Lesson, User

router = APIRouter(prefix="/ai", tags=["ai"])


@router.get("/status")
def ai_status(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    configured, key_source, _ = account_key_status(db, current_user, request_mistral_key(request))
    return {
        "configured": configured,
        "model": settings.mistral_model,
        "key_source": key_source,
        "language": language_for(current_user),
    }


def handle_ai_error(error: AIProviderError) -> None:
    if isinstance(error, AIQuotaExceeded):
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="AI usage quota exceeded")
    if isinstance(error, AIProviderUnavailable):
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="AI provider is not configured or unavailable")
    raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="AI provider returned an invalid response")


@router.post("/tutor", response_model=TutorResponse)
async def tutor(
    payload: TutorRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    provider: AIProvider = Depends(get_ai_provider),
):
    if payload.lesson_id is not None and db.get(Lesson, payload.lesson_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lesson not found")
    try:
        return await AITutorService(db, current_user, provider).tutor(payload.question, payload.lesson_id)
    except AIProviderError as error:
        handle_ai_error(error)


@router.post("/hints/{exercise_id}", response_model=HintResponse)
async def hint(
    exercise_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    provider: AIProvider = Depends(get_ai_provider),
):
    try:
        result = await AITutorService(db, current_user, provider).hint(exercise_id)
    except AIProviderError as error:
        handle_ai_error(error)
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Exercise not found")
    return result


@router.post("/exercises", response_model=ExerciseGenerationResponse)
async def generate_exercises(
    payload: ExerciseGenerationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_content_manager),
    provider: AIProvider = Depends(get_ai_provider),
):
    try:
        result = await AITutorService(db, current_user, provider).generate_exercises(
            payload.lesson_id,
            payload.count,
            payload.save,
        )
    except AIProviderError as error:
        handle_ai_error(error)
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lesson not found")
    return result


@router.get("/usage", response_model=AIQuotaInfo)
def read_ai_usage(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_quota_info(db, current_user)
