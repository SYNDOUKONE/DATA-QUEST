from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import admin_service
from app.ai.keys import account_key_record, encrypt_api_key
from app.ai.provider import AIProviderUnavailable
from app.admin_schemas import (
    AdminOverview,
    AdminUserRead,
    AdminUserUpdate,
    AIKeyStatus,
    AIKeyUpdate,
    AIUsageAdminRead,
    AnnouncementCreate,
    AnnouncementUpdate,
    CourseCreate,
    ExerciseCreate,
    ExerciseUpdate,
    LessonCreate,
    ModuleCreate,
    ReportUpdate,
    SchoolCreate,
    SchoolUpdate,
    SubscriptionAdminRead,
)
from app.database import get_db
from app.deps import require_administrator, require_content_manager, require_super_administrator
from app.models import Announcement, Course, Exercise, Lesson, Module, ProjectSubmission, Report, School, User, UserAIKey
from app.monitoring import metrics_snapshot
from app.practice_schemas import ProjectSubmissionReview

router = APIRouter(prefix="/admin", tags=["admin"])


def commit_action(db: Session, actor: User, action: str, entity_type: str, entity_id: int | str | None = None, details: dict | None = None) -> None:
    admin_service.log_action(db, actor, action, entity_type, entity_id, details)
    db.commit()


@router.get("/overview", response_model=AdminOverview)
def overview(db: Session = Depends(get_db), current_user: User = Depends(require_administrator)):
    return admin_service.get_overview(db)


@router.get("/metrics")
def request_metrics(current_user: User = Depends(require_administrator)):
    return metrics_snapshot()


@router.get("/users", response_model=list[AdminUserRead])
def list_users(db: Session = Depends(get_db), current_user: User = Depends(require_administrator)):
    return db.scalars(select(User).order_by(User.id)).all()


@router.patch("/users/{user_id}", response_model=AdminUserRead)
def update_user(
    user_id: int,
    payload: AdminUserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_administrator),
):
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    if user.id == current_user.id and payload.role is not None and payload.role != "super_admin":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot demote the current super administrator")
    changes = payload.model_dump(exclude_unset=True)
    for field, value in changes.items():
        setattr(user, field, value)
    commit_action(db, current_user, "user.updated", "user", user.id, {"fields": list(changes)})
    return user


def _ai_key_status(user: User, record: UserAIKey | None) -> AIKeyStatus:
    return AIKeyStatus(
        user_id=user.id,
        username=user.username,
        configured=record is not None,
        updated_at=record.updated_at if record is not None else None,
    )


@router.get("/ai-keys", response_model=list[AIKeyStatus])
def list_ai_keys(db: Session = Depends(get_db), current_user: User = Depends(require_administrator)):
    users = db.scalars(select(User).order_by(User.id)).all()
    records = {
        record.user_id: record
        for record in db.scalars(select(UserAIKey)).all()
    }
    return [_ai_key_status(user, records.get(user.id)) for user in users]


@router.put("/users/{user_id}/ai-key", response_model=AIKeyStatus)
def upsert_ai_key(
    user_id: int,
    payload: AIKeyUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_administrator),
):
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    try:
        encrypted_key = encrypt_api_key(payload.api_key)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid API key") from error
    except AIProviderUnavailable as error:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(error)) from error

    record = account_key_record(db, user)
    if record is None:
        record = UserAIKey(user_id=user.id, encrypted_key=encrypted_key)
        db.add(record)
    else:
        record.encrypted_key = encrypted_key
    commit_action(db, current_user, "ai_key.updated", "user", user.id, {"configured": True})
    return _ai_key_status(user, record)


@router.delete("/users/{user_id}/ai-key", response_model=AIKeyStatus)
def delete_ai_key(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_administrator),
):
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    record = account_key_record(db, user)
    if record is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="AI key not configured")
    db.delete(record)
    commit_action(db, current_user, "ai_key.deleted", "user", user.id, {"configured": False})
    return _ai_key_status(user, None)


@router.get("/schools")
def list_schools(db: Session = Depends(get_db), current_user: User = Depends(require_content_manager)):
    schools = db.scalars(select(School).order_by(School.position, School.id)).all()
    return [
        {"id": school.id, "slug": school.slug, "name": school.name, "description": school.description, "position": school.position}
        for school in schools
    ]


@router.post("/schools", status_code=status.HTTP_201_CREATED)
def create_school(
    payload: SchoolCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_content_manager),
):
    school = School(**payload.model_dump())
    db.add(school)
    db.flush()
    commit_action(db, current_user, "school.created", "school", school.id)
    return {"id": school.id, "slug": school.slug, "name": school.name}


@router.patch("/schools/{school_id}")
def update_school(
    school_id: int,
    payload: SchoolUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_content_manager),
):
    school = db.get(School, school_id)
    if school is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="School not found")
    changes = payload.model_dump(exclude_unset=True)
    for field, value in changes.items():
        setattr(school, field, value)
    commit_action(db, current_user, "school.updated", "school", school.id, {"fields": list(changes)})
    return {"id": school.id, "slug": school.slug, "name": school.name}


@router.post("/courses", status_code=status.HTTP_201_CREATED)
def create_course(
    payload: CourseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_content_manager),
):
    from app.models import LearningPath

    if db.get(LearningPath, payload.learning_path_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Learning path not found")
    course = Course(**payload.model_dump())
    db.add(course)
    db.flush()
    commit_action(db, current_user, "course.created", "course", course.id)
    return {"id": course.id, "slug": course.slug, "title": course.title}


@router.post("/modules", status_code=status.HTTP_201_CREATED)
def create_module(
    payload: ModuleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_content_manager),
):
    if db.get(Course, payload.course_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")
    module = Module(**payload.model_dump())
    db.add(module)
    db.flush()
    commit_action(db, current_user, "module.created", "module", module.id)
    return {"id": module.id, "title": module.title}


@router.post("/lessons", status_code=status.HTTP_201_CREATED)
def create_lesson(
    payload: LessonCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_content_manager),
):
    if db.get(Module, payload.module_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Module not found")
    lesson = Lesson(
        **payload.model_dump(exclude={"content"}),
        content=[block.model_dump() for block in payload.content],
    )
    db.add(lesson)
    db.flush()
    commit_action(db, current_user, "lesson.created", "lesson", lesson.id)
    return {"id": lesson.id, "slug": lesson.slug, "title": lesson.title}


@router.post("/exercises", status_code=status.HTTP_201_CREATED)
def create_exercise(
    payload: ExerciseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_content_manager),
):
    if db.get(Lesson, payload.lesson_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lesson not found")
    exercise = Exercise(**payload.model_dump())
    db.add(exercise)
    db.flush()
    commit_action(db, current_user, "exercise.created", "exercise", exercise.id)
    return {"id": exercise.id, "prompt": exercise.prompt}


@router.patch("/exercises/{exercise_id}")
def update_exercise(
    exercise_id: int,
    payload: ExerciseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_content_manager),
):
    exercise = db.get(Exercise, exercise_id)
    if exercise is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Exercise not found")
    changes = payload.model_dump(exclude_unset=True)
    for field, value in changes.items():
        setattr(exercise, field, value)
    commit_action(db, current_user, "exercise.updated", "exercise", exercise.id, {"fields": list(changes)})
    return {"id": exercise.id, "prompt": exercise.prompt}


@router.get("/announcements")
def list_announcements(db: Session = Depends(get_db), current_user: User = Depends(require_administrator)):
    announcements = db.scalars(select(Announcement).order_by(Announcement.created_at.desc())).all()
    return [
        {
            "id": announcement.id,
            "title": announcement.title,
            "content": announcement.content,
            "is_published": announcement.is_published,
            "created_at": announcement.created_at,
        }
        for announcement in announcements
    ]


@router.post("/announcements", status_code=status.HTTP_201_CREATED)
def create_announcement(
    payload: AnnouncementCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_administrator),
):
    announcement = Announcement(**payload.model_dump())
    db.add(announcement)
    db.flush()
    commit_action(db, current_user, "announcement.created", "announcement", announcement.id)
    return {"id": announcement.id, "title": announcement.title, "is_published": announcement.is_published}


@router.patch("/announcements/{announcement_id}")
def update_announcement(
    announcement_id: int,
    payload: AnnouncementUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_administrator),
):
    announcement = db.get(Announcement, announcement_id)
    if announcement is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Announcement not found")
    changes = payload.model_dump(exclude_unset=True)
    for field, value in changes.items():
        setattr(announcement, field, value)
    commit_action(db, current_user, "announcement.updated", "announcement", announcement.id, {"fields": list(changes)})
    return {"id": announcement.id, "title": announcement.title, "is_published": announcement.is_published}


@router.get("/reports")
def list_reports(db: Session = Depends(get_db), current_user: User = Depends(require_administrator)):
    rows = db.execute(select(Report, User.username).join(User, User.id == Report.user_id).order_by(Report.created_at.desc())).all()
    return [
        {"id": report.id, "username": username, "reason": report.reason, "status": report.status, "created_at": report.created_at}
        for report, username in rows
    ]


@router.patch("/reports/{report_id}")
def update_report(
    report_id: int,
    payload: ReportUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_administrator),
):
    report = db.get(Report, report_id)
    if report is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found")
    report.status = payload.status
    commit_action(db, current_user, "report.updated", "report", report.id, {"status": report.status})
    return {"id": report.id, "status": report.status}


@router.patch("/project-submissions/{submission_id}")
def review_project_submission(
    submission_id: int,
    payload: ProjectSubmissionReview,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_administrator),
):
    submission = db.get(ProjectSubmission, submission_id)
    if submission is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project submission not found")
    submission.status = payload.status
    submission.reviewed_at = datetime.now(timezone.utc)
    commit_action(db, current_user, "project_submission.reviewed", "project_submission", submission.id, {"status": submission.status})
    return {"id": submission.id, "status": submission.status, "reviewed_at": submission.reviewed_at}


@router.get("/ai-usage", response_model=list[AIUsageAdminRead])
def ai_usage(db: Session = Depends(get_db), current_user: User = Depends(require_administrator)):
    return admin_service.get_ai_usage(db)


@router.get("/subscriptions", response_model=list[SubscriptionAdminRead])
def subscriptions(db: Session = Depends(get_db), current_user: User = Depends(require_administrator)):
    return admin_service.get_subscriptions(db)


@router.get("/audit-logs")
def audit_logs(db: Session = Depends(get_db), current_user: User = Depends(require_administrator)):
    return admin_service.get_audit_logs(db)
