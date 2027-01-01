from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import gamification_service
from app.database import get_db
from app.deps import get_current_user
from app.gamification_schemas import (
    ChallengeClaimResult,
    ChallengeRead,
    FriendRead,
    GamificationSummary,
    HeartRecoveryResult,
    LeaderboardResponse,
    PrivacyUpdate,
    TimezoneUpdate,
)
from app.models import User

router = APIRouter(prefix="/gamification", tags=["gamification"])


@router.get("/summary", response_model=GamificationSummary)
def read_summary(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return gamification_service.get_summary(db, current_user)


@router.patch("/timezone", response_model=GamificationSummary)
def change_timezone(
    payload: TimezoneUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        gamification_service.update_timezone(db, current_user, payload.timezone)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid timezone")
    return gamification_service.get_summary(db, current_user)


@router.patch("/privacy", response_model=GamificationSummary)
def change_privacy(
    payload: PrivacyUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    gamification_service.update_privacy(db, current_user, payload.is_listed)
    return gamification_service.get_summary(db, current_user)


@router.post("/hearts/recover", response_model=HeartRecoveryResult)
def recover_heart(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return gamification_service.recover_heart(db, current_user)


@router.get("/challenges", response_model=list[ChallengeRead])
def read_challenges(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return gamification_service.list_challenges(db, current_user)


@router.post("/challenges/{slug}/claim", response_model=ChallengeClaimResult)
def claim_challenge(
    slug: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = gamification_service.claim_challenge(db, current_user, slug)
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Challenge not found for today")
    return result


@router.get("/leaderboards", response_model=LeaderboardResponse)
def read_leaderboard(
    period: str = "global",
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return gamification_service.get_leaderboard(db, current_user, period)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid leaderboard period")


@router.get("/friends", response_model=list[FriendRead])
def read_friends(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return gamification_service.list_friends(db, current_user)


@router.post("/friends/{username}/accept", response_model=FriendRead)
def accept_friend(
    username: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    friend = gamification_service.accept_friend(db, current_user, username)
    if friend is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Friend request not found")
    return friend


@router.post("/friends/{username}", response_model=FriendRead)
def add_friend(
    username: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    friend = gamification_service.add_friend(db, current_user, username)
    if friend is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return friend
