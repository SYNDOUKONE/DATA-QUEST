from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import gamification_service, learning_service
from app.database import get_db
from app.deps import get_current_user
from app.learning_schemas import (
    ExerciseResult,
    ExerciseSubmit,
    LessonCompleteResult,
    LessonDetail,
    LearningPathDetail,
    ProgressSummary,
    SchoolWithPaths,
)
from app.models import User

router = APIRouter(prefix="/learning", tags=["learning"])


@router.get("/schools", response_model=list[SchoolWithPaths])
def list_schools(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return learning_service.list_schools(db, current_user)


@router.get("/paths/{slug}", response_model=LearningPathDetail)
def read_path(slug: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    path = learning_service.get_path_detail(db, current_user, slug)
    if path is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Learning path not found")
    return path


@router.get("/lessons/{lesson_id}", response_model=LessonDetail)
def read_lesson(
    lesson_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        lesson = learning_service.get_lesson_detail(db, current_user, lesson_id)
    except learning_service.LessonLocked as error:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(error)) from error
    if lesson is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lesson not found")
    return lesson


@router.post("/exercises/{exercise_id}/submit", response_model=ExerciseResult)
def submit_exercise(
    exercise_id: int,
    payload: ExerciseSubmit,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        result = learning_service.submit_exercise(db, current_user, exercise_id, payload.answer)
    except learning_service.LessonLocked as error:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(error)) from error
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Exercise not found")
    gamification_service.record_activity(db, current_user, incorrect=not result.is_correct)
    return result


@router.post("/lessons/{lesson_id}/complete", response_model=LessonCompleteResult)
def complete_lesson(
    lesson_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        result = learning_service.complete_lesson(db, current_user, lesson_id)
    except learning_service.LessonLocked as error:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(error)) from error
    except learning_service.LessonCompletionNotReady as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error))
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lesson not found")
    gamification_service.record_activity(db, current_user)
    return result


@router.get("/progress", response_model=ProgressSummary)
def read_progress(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return learning_service.get_progress_summary(db, current_user)
