from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.avatars import default_avatar
from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.schemas import AvatarUpdate, LanguageUpdate, UserRead

router = APIRouter(prefix="/profile", tags=["profile"])


@router.patch("/avatar", response_model=UserRead)
def update_avatar(
    payload: AvatarUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> User:
    changes = payload.model_dump(exclude_unset=True, exclude_none=True)
    if not changes:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No avatar changes provided")
    current_user.avatar = {**default_avatar(), **(current_user.avatar or {}), **changes}
    db.commit()
    db.refresh(current_user)
    return current_user


@router.patch("/language", response_model=UserRead)
def update_language(
    payload: LanguageUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> User:
    current_user.language = payload.language
    db.commit()
    db.refresh(current_user)
    return current_user
