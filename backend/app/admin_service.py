from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.admin_schemas import AIUsageAdminRead, AuditLogRead, AdminOverview, SubscriptionAdminRead
from app.models import AIUsage, AuditLog, Lesson, Report, School, SubscriptionPlan, User, UserSubscription


def log_action(
    db: Session,
    actor: User,
    action: str,
    entity_type: str,
    entity_id: str | int | None = None,
    details: dict | None = None,
) -> None:
    db.add(
        AuditLog(
            user_id=actor.id,
            action=action,
            entity_type=entity_type,
            entity_id=str(entity_id) if entity_id is not None else None,
            details=details,
        )
    )


def get_overview(db: Session) -> AdminOverview:
    return AdminOverview(
        users_count=db.scalar(select(func.count(User.id))) or 0,
        schools_count=db.scalar(select(func.count(School.id))) or 0,
        lessons_count=db.scalar(select(func.count(Lesson.id))) or 0,
        active_subscriptions=db.scalar(
            select(func.count(UserSubscription.id)).where(UserSubscription.status == "active")
        ) or 0,
        ai_tokens_used=db.scalar(select(func.coalesce(func.sum(AIUsage.total_tokens), 0))) or 0,
        open_reports=db.scalar(select(func.count(Report.id)).where(Report.status == "open")) or 0,
    )


def get_audit_logs(db: Session, limit: int = 100) -> list[AuditLogRead]:
    rows = db.execute(
        select(AuditLog, User.username)
        .outerjoin(User, User.id == AuditLog.user_id)
        .order_by(AuditLog.created_at.desc())
        .limit(limit)
    ).all()
    return [
        AuditLogRead(
            id=log.id,
            user_id=log.user_id,
            username=username,
            action=log.action,
            entity_type=log.entity_type,
            entity_id=log.entity_id,
            details=log.details,
            created_at=log.created_at,
        )
        for log, username in rows
    ]


def get_ai_usage(db: Session, limit: int = 100) -> list[AIUsageAdminRead]:
    rows = db.execute(
        select(AIUsage, User.username)
        .join(User, User.id == AIUsage.user_id)
        .order_by(AIUsage.created_at.desc())
        .limit(limit)
    ).all()
    return [
        AIUsageAdminRead(
            id=usage.id,
            username=username,
            provider=usage.provider,
            model=usage.model,
            endpoint=usage.endpoint,
            total_tokens=usage.total_tokens,
            created_at=usage.created_at,
        )
        for usage, username in rows
    ]


def get_subscriptions(db: Session) -> list[SubscriptionAdminRead]:
    rows = db.execute(
        select(UserSubscription, User.username, SubscriptionPlan.name)
        .join(User, User.id == UserSubscription.user_id)
        .join(SubscriptionPlan, SubscriptionPlan.id == UserSubscription.plan_id)
        .order_by(UserSubscription.created_at.desc())
    ).all()
    return [
        SubscriptionAdminRead(
            id=subscription.id,
            username=username,
            plan_name=plan_name,
            status=subscription.status,
            current_period_end=subscription.current_period_end,
        )
        for subscription, username, plan_name in rows
    ]
