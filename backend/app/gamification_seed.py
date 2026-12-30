from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Badge, DailyChallenge

BADGES = [
    ("first_lesson", "First Lesson", "Terminez votre première leçon.", "book-open", "lessons", 1),
    ("python_explorer", "Python Explorer", "Terminez trois leçons Python.", "code-2", "python_lessons", 3),
    ("sql_master", "SQL Master", "Terminez le parcours SQL Academy.", "database", "path", 1),
    ("seven_day_streak", "Seven-Day Streak", "Apprenez sept jours consécutifs.", "flame", "streak", 7),
    ("perfect_quiz", "Perfect Quiz", "Réussissez tous les exercices d’une leçon.", "target", "perfect_quiz", 1),
    ("data_engineer", "Data Engineer", "Terminez le parcours Big Data Engineering.", "pipeline", "path", 1),
    ("ai_builder", "AI Builder", "Terminez le parcours Generative AI.", "sparkles", "path", 1),
    ("quest_champion", "Quest Champion", "Atteignez 2 200 XP.", "trophy", "xp", 2200),
]


def seed_gamification(db: Session) -> None:
    for slug, name, description, icon, requirement_type, requirement_value in BADGES:
        if db.scalar(select(Badge).where(Badge.slug == slug)) is None:
            db.add(
                Badge(
                    slug=slug,
                    name=name,
                    description=description,
                    icon=icon,
                    requirement_type=requirement_type,
                    requirement_value=requirement_value,
                )
            )

    today = datetime.now(timezone.utc).date()
    date_suffix = today.isoformat()
    challenges = [
        ("python", "Défi Python", "Réussissez un exercice Python aujourd’hui.", 50, 5),
        ("sql", "Défi SQL", "Pratiquez une requête SQL aujourd’hui.", 50, 5),
        ("ai", "Défi IA", "Explorez une notion d’intelligence artificielle.", 50, 5),
    ]
    for slug, title, description, xp_reward, gems_reward in challenges:
        challenge_slug = f"daily-{slug}-{date_suffix}"
        if db.scalar(select(DailyChallenge).where(DailyChallenge.slug == challenge_slug)) is None:
            db.add(
                DailyChallenge(
                    slug=challenge_slug,
                    title=title,
                    description=description,
                    xp_reward=xp_reward,
                    gems_reward=gems_reward,
                    active_date=today,
                )
            )
