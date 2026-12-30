from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.admin_schemas import AnnouncementRead, ReportCreate
from app.database import get_db
from app.deps import get_current_user
from app.models import Announcement, Report, User

router = APIRouter(tags=["community"])


@router.get("/announcements", response_model=list[AnnouncementRead])
def published_announcements(db: Session = Depends(get_db)):
    announcements = db.scalars(
        select(Announcement).where(Announcement.is_published.is_(True)).order_by(Announcement.created_at.desc())
    ).all()
    return announcements


@router.post("/reports", status_code=status.HTTP_201_CREATED)
def create_report(
    payload: ReportCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    report = Report(user_id=current_user.id, reason=payload.reason)
    db.add(report)
    db.commit()
    db.refresh(report)
    return {"id": report.id, "status": report.status}
