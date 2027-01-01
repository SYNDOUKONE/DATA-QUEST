from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.avatars import default_avatar
from app.gamification_schemas import (
    BadgeRead,
    ChallengeClaimResult,
    ChallengeRead,
    FriendRead,
    GamificationSummary,
    HeartRecoveryResult,
    LevelInfo,
    LeaderboardEntry,
    LeaderboardResponse,
)
from app.learning_service import award_xp, total_xp
from app.models import (
    Badge,
    ChallengeAttempt,
    Course,
    DailyChallenge,
    ExerciseAttempt,
    Friendship,
    Lesson,
    LearningPath,
    Module,
    School,
    User,
    UserBadge,
    UserProgress,
    UserStats,
    XPTransaction,
)

LEVELS = [
    (0, "Beginner"),
    (100, "Explorer"),
    (300, "Apprentice"),
    (600, "Practitioner"),
    (1000, "Advanced"),
    (1500, "Expert"),
    (2200, "Master"),
]
MAX_HEARTS = 5
HEART_RECOVERY_COST = 20


def get_or_create_stats(db: Session, user: User) -> UserStats:
    stats = db.get(UserStats, user.id)
    if stats is None:
        stats = UserStats(user_id=user.id)
        db.add(stats)
        db.commit()
        db.refresh(stats)
    return stats


def level_info(xp: int) -> LevelInfo:
    current_index = 0
    next_threshold = None
    for index, (threshold, _) in enumerate(LEVELS):
        if xp >= threshold:
            current_index = index
        else:
            next_threshold = threshold
            break
    current_threshold, current_name = LEVELS[current_index]
    if next_threshold is None:
        progress_rate = 100.0
    else:
        progress_rate = round(((xp - current_threshold) / (next_threshold - current_threshold)) * 100, 1)
    return LevelInfo(
        level=current_index + 1,
        name=current_name,
        current_xp=xp,
        next_level_xp=next_threshold,
        progress_rate=progress_rate,
    )


def award_badge(db: Session, user: User, slug: str) -> bool:
    badge = db.scalar(select(Badge).where(Badge.slug == slug))
    if badge is None:
        return False
    existing = db.scalar(
        select(UserBadge).where(UserBadge.user_id == user.id, UserBadge.badge_id == badge.id)
    )
    if existing is not None:
        return False
    db.add(UserBadge(user_id=user.id, badge_id=badge.id))
    return True


def completed_count_for_school(db: Session, user_id: int, school_slug: str) -> tuple[int, int]:
    lesson_rows = db.execute(
        select(Lesson.id)
        .join(Module, Lesson.module_id == Module.id)
        .join(Course, Module.course_id == Course.id)
        .join(LearningPath, Course.learning_path_id == LearningPath.id)
        .join(School, LearningPath.school_id == School.id)
        .where(School.slug == school_slug, Lesson.is_published.is_(True))
    ).all()
    lesson_ids = [row[0] for row in lesson_rows]
    if not lesson_ids:
        return 0, 0
    completed = set(
        db.scalars(
            select(UserProgress.lesson_id).where(
                UserProgress.user_id == user_id,
                UserProgress.lesson_id.in_(lesson_ids),
            )
        ).all()
    )
    return len(completed), len(lesson_ids)


def path_completed(db: Session, user_id: int, school_slug: str) -> bool:
    completed, total = completed_count_for_school(db, user_id, school_slug)
    return total > 0 and completed == total


def check_badges(db: Session, user: User) -> None:
    completed_lessons = len(
        db.scalars(select(UserProgress.lesson_id).where(UserProgress.user_id == user.id)).all()
    )
    xp = total_xp(db, user.id)
    stats = get_or_create_stats(db, user)

    if completed_lessons >= 1:
        award_badge(db, user, "first_lesson")
    python_completed, _ = completed_count_for_school(db, user.id, "python-academy")
    if python_completed >= 3:
        award_badge(db, user, "python_explorer")
    if stats.current_streak >= 7:
        award_badge(db, user, "seven_day_streak")
    if path_completed(db, user.id, "sql-academy"):
        award_badge(db, user, "sql_master")
    if path_completed(db, user.id, "big-data-engineering"):
        award_badge(db, user, "data_engineer")
    if path_completed(db, user.id, "generative-ai"):
        award_badge(db, user, "ai_builder")
    if xp >= 2200:
        award_badge(db, user, "quest_champion")

    correct_exercise_ids = set(
        db.scalars(
            select(ExerciseAttempt.exercise_id).where(
                ExerciseAttempt.user_id == user.id,
                ExerciseAttempt.is_correct.is_(True),
            )
        ).all()
    )
    lessons = db.scalars(select(Lesson).options(selectinload(Lesson.exercises))).all()
    for lesson in lessons:
        if lesson.exercises and all(exercise.id in correct_exercise_ids for exercise in lesson.exercises):
            award_badge(db, user, "perfect_quiz")
            break
    db.commit()


def record_activity(db: Session, user: User, incorrect: bool = False) -> None:
    stats = get_or_create_stats(db, user)
    try:
        local_timezone = ZoneInfo(stats.timezone)
    except ZoneInfoNotFoundError:
        local_timezone = timezone.utc
    today = datetime.now(local_timezone).date()
    if stats.last_active_date != today:
        if stats.last_active_date == today - timedelta(days=1):
            stats.current_streak += 1
        else:
            stats.current_streak = 1
        stats.longest_streak = max(stats.longest_streak, stats.current_streak)
        stats.last_active_date = today
    if incorrect:
        stats.hearts = max(0, stats.hearts - 1)
    db.commit()
    check_badges(db, user)


def get_summary(db: Session, user: User) -> GamificationSummary:
    stats = get_or_create_stats(db, user)
    check_badges(db, user)
    xp = total_xp(db, user.id)
    badge_rows = db.execute(
        select(Badge, UserBadge.awarded_at)
        .outerjoin(UserBadge, and_(UserBadge.badge_id == Badge.id, UserBadge.user_id == user.id))
        .order_by(Badge.id)
    ).all()
    badges = [
        BadgeRead(
            id=badge.id,
            slug=badge.slug,
            name=badge.name,
            description=badge.description,
            icon=badge.icon,
            awarded=awarded_at is not None,
            awarded_at=awarded_at,
        )
        for badge, awarded_at in badge_rows
    ]
    return GamificationSummary(
        total_xp=xp,
        level=level_info(xp),
        current_streak=stats.current_streak,
        longest_streak=stats.longest_streak,
        hearts=stats.hearts,
        gems=stats.gems,
        is_listed=stats.is_listed,
        timezone=stats.timezone,
        badges=badges,
    )


def list_challenges(db: Session, user: User) -> list[ChallengeRead]:
    today = datetime.now(timezone.utc).date()
    challenges = db.scalars(select(DailyChallenge).where(DailyChallenge.active_date == today)).all()
    attempted_ids = set(
        db.scalars(
            select(ChallengeAttempt.challenge_id).where(ChallengeAttempt.user_id == user.id)
        ).all()
    )
    return [
        ChallengeRead(
            id=challenge.id,
            slug=challenge.slug,
            title=challenge.title,
            description=challenge.description,
            xp_reward=challenge.xp_reward,
            gems_reward=challenge.gems_reward,
            claimed=challenge.id in attempted_ids,
        )
        for challenge in challenges
    ]


def claim_challenge(db: Session, user: User, slug: str) -> ChallengeClaimResult | None:
    today = datetime.now(timezone.utc).date()
    challenge = db.scalar(
        select(DailyChallenge).where(DailyChallenge.slug == slug, DailyChallenge.active_date == today)
    )
    if challenge is None:
        return None
    existing = db.scalar(
        select(ChallengeAttempt).where(
            ChallengeAttempt.user_id == user.id,
            ChallengeAttempt.challenge_id == challenge.id,
        )
    )
    if existing is not None:
        stats = get_or_create_stats(db, user)
        return ChallengeClaimResult(
            challenge_id=challenge.id,
            claimed=True,
            xp_awarded=0,
            gems_awarded=0,
            total_xp=total_xp(db, user.id),
            total_gems=stats.gems,
        )

    db.add(ChallengeAttempt(user_id=user.id, challenge_id=challenge.id))
    xp_awarded = award_xp(
        db,
        user,
        challenge.xp_reward,
        "challenge",
        challenge.id,
        f"Défi quotidien : {challenge.title}",
    )
    stats = get_or_create_stats(db, user)
    stats.gems += challenge.gems_reward
    db.commit()
    record_activity(db, user)
    return ChallengeClaimResult(
        challenge_id=challenge.id,
        claimed=True,
        xp_awarded=xp_awarded,
        gems_awarded=challenge.gems_reward,
        total_xp=total_xp(db, user.id),
        total_gems=stats.gems,
    )


def get_leaderboard(db: Session, user: User, period: str) -> LeaderboardResponse:
    since = None
    if period == "weekly":
        since = datetime.now(timezone.utc) - timedelta(days=7)
    elif period == "monthly":
        since = datetime.now(timezone.utc) - timedelta(days=30)
    elif period not in {"global", "friends"}:
        raise ValueError("Invalid leaderboard period")

    xp_condition = XPTransaction.user_id == User.id
    if since is not None:
        xp_condition = and_(xp_condition, XPTransaction.created_at >= since)
    rows = db.execute(
        select(User.id, User.username, func.coalesce(func.sum(XPTransaction.amount), 0), UserStats.is_listed)
        .outerjoin(XPTransaction, xp_condition)
        .outerjoin(UserStats, UserStats.user_id == User.id)
        .group_by(User.id, User.username, UserStats.is_listed)
    ).all()

    allowed_ids = None
    if period == "friends":
        allowed_ids = {user.id}
        friendships = db.execute(
            select(Friendship.user_id, Friendship.friend_id).where(
                or_(Friendship.user_id == user.id, Friendship.friend_id == user.id),
                Friendship.status == "accepted",
            )
        ).all()
        for friendship in friendships:
            allowed_ids.add(friendship.friend_id if friendship.user_id == user.id else friendship.user_id)

    filtered_rows = [
        row for row in rows if row[3] is not False and (allowed_ids is None or row[0] in allowed_ids)
    ]
    filtered_rows.sort(key=lambda row: (-row[2], row[1].lower()))
    visible_rows = filtered_rows[:50]
    avatars = {}
    if visible_rows:
        avatars = {
            item.id: item.avatar or default_avatar()
            for item in db.scalars(select(User).where(User.id.in_([row[0] for row in visible_rows]))).all()
        }
    entries = [
        LeaderboardEntry(
            rank=index,
            user_id=row[0],
            username=row[1],
            avatar=avatars.get(row[0], default_avatar()),
            total_xp=row[2],
        )
        for index, row in enumerate(visible_rows, start=1)
    ]
    return LeaderboardResponse(period=period, entries=entries)


def _friendship_between(db: Session, user_id: int, other_id: int) -> Friendship | None:
    return db.scalar(
        select(Friendship).where(
            or_(
                and_(Friendship.user_id == user_id, Friendship.friend_id == other_id),
                and_(Friendship.user_id == other_id, Friendship.friend_id == user_id),
            )
        )
    )


def _friend_read(friend: User, friendship: Friendship, current_user: User) -> FriendRead:
    if friendship.status == "accepted":
        status = "accepted"
        direction = "accepted"
        added = True
    elif friendship.user_id == current_user.id:
        status = "pending"
        direction = "outgoing"
        added = False
    else:
        status = "pending"
        direction = "incoming"
        added = False
    return FriendRead(
        id=friend.id,
        username=friend.username,
        avatar=friend.avatar or default_avatar(),
        status=status,
        direction=direction,
        added=added,
    )


def list_friends(db: Session, user: User) -> list[FriendRead]:
    friendships = db.scalars(
        select(Friendship)
        .where(or_(Friendship.user_id == user.id, Friendship.friend_id == user.id))
        .order_by(Friendship.created_at.desc())
    ).all()
    result = []
    for friendship in friendships:
        other_id = friendship.friend_id if friendship.user_id == user.id else friendship.user_id
        friend = db.get(User, other_id)
        if friend is not None:
            result.append(_friend_read(friend, friendship, user))
    return result


def add_friend(db: Session, user: User, username: str) -> FriendRead | None:
    friend = db.scalar(select(User).where(User.username == username))
    if friend is None or friend.id == user.id:
        return None
    friendship = _friendship_between(db, user.id, friend.id)
    if friendship is None:
        friendship = Friendship(user_id=user.id, friend_id=friend.id, status="pending")
        db.add(friendship)
        db.commit()
    return _friend_read(friend, friendship, user)


def accept_friend(db: Session, user: User, username: str) -> FriendRead | None:
    requester = db.scalar(select(User).where(User.username == username))
    if requester is None or requester.id == user.id:
        return None
    friendship = db.scalar(
        select(Friendship).where(
            Friendship.user_id == requester.id,
            Friendship.friend_id == user.id,
            Friendship.status == "pending",
        )
    )
    if friendship is None:
        return None
    friendship.status = "accepted"
    db.commit()
    return _friend_read(requester, friendship, user)


def update_timezone(db: Session, user: User, value: str) -> UserStats:
    try:
        ZoneInfo(value)
    except ZoneInfoNotFoundError:
        raise ValueError("Invalid timezone")
    stats = get_or_create_stats(db, user)
    stats.timezone = value
    db.commit()
    return stats


def update_privacy(db: Session, user: User, is_listed: bool) -> UserStats:
    stats = get_or_create_stats(db, user)
    stats.is_listed = is_listed
    db.commit()
    return stats


def recover_heart(db: Session, user: User) -> HeartRecoveryResult:
    stats = get_or_create_stats(db, user)
    if stats.hearts >= MAX_HEARTS or stats.gems < HEART_RECOVERY_COST:
        return HeartRecoveryResult(recovered=False, hearts=stats.hearts, gems=stats.gems)
    stats.gems -= HEART_RECOVERY_COST
    stats.hearts += 1
    db.commit()
    return HeartRecoveryResult(recovered=True, hearts=stats.hearts, gems=stats.gems)
