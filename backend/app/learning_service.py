from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.i18n import exercise_localization, language_for, lesson_localization, translated_field
from app.learning_schemas import (
    CourseRead,
    ExercisePublic,
    ExerciseResult,
    LessonCompleteResult,
    LessonDetail,
    LessonSummary,
    LearningPathDetail,
    LearningPathSummary,
    ModuleRead,
    ProgressSummary,
    SchoolWithPaths,
)
from app.models import (
    Course,
    Exercise,
    ExerciseAttempt,
    Lesson,
    LearningPath,
    Module,
    School,
    User,
    UserProgress,
    XPTransaction,
)


class LessonCompletionNotReady(Exception):
    pass


class LessonLocked(Exception):
    pass


LESSON_LOCKED_MESSAGE = "Complete the previous lesson before accessing this lesson"


def total_xp(db: Session, user_id: int) -> int:
    return db.scalar(
        select(func.coalesce(func.sum(XPTransaction.amount), 0)).where(XPTransaction.user_id == user_id)
    ) or 0


def completed_lesson_ids(db: Session, user_id: int) -> set[int]:
    return set(db.scalars(select(UserProgress.lesson_id).where(UserProgress.user_id == user_id)).all())


def lesson_access_map(lessons: list[Lesson], completed: set[int]) -> dict[int, bool]:
    access: dict[int, bool] = {}
    previous_id: int | None = None
    for lesson in lessons:
        access[lesson.id] = lesson.id in completed or previous_id is None or previous_id in completed
        previous_id = lesson.id
    return access


def _course_lessons(db: Session, course_id: int) -> list[Lesson]:
    return db.scalars(
        select(Lesson)
        .join(Module, Lesson.module_id == Module.id)
        .where(Module.course_id == course_id, Lesson.is_published.is_(True))
        .order_by(Module.position, Module.id, Lesson.position, Lesson.id)
    ).all()


def lesson_is_unlocked(db: Session, user: User, lesson: Lesson) -> bool:
    course_id = db.scalar(select(Module.course_id).where(Module.id == lesson.module_id))
    if course_id is None:
        return True
    access = lesson_access_map(_course_lessons(db, course_id), completed_lesson_ids(db, user.id))
    return access.get(lesson.id, True)


def ensure_lesson_unlocked(db: Session, user: User, lesson: Lesson) -> None:
    if not lesson_is_unlocked(db, user, lesson):
        raise LessonLocked(LESSON_LOCKED_MESSAGE)


def module_is_completed(db: Session, user: User, module: Module) -> bool:
    lesson_ids = set(
        db.scalars(
            select(Lesson.id).where(Lesson.module_id == module.id, Lesson.is_published.is_(True))
        ).all()
    )
    if not lesson_ids:
        return False
    completed = set(
        db.scalars(
            select(UserProgress.lesson_id).where(
                UserProgress.user_id == user.id,
                UserProgress.lesson_id.in_(lesson_ids),
            )
        ).all()
    )
    return completed == lesson_ids


def award_xp(
    db: Session,
    user: User,
    amount: int,
    source_type: str,
    source_id: int,
    description: str,
) -> int:
    existing = db.scalar(
        select(XPTransaction).where(
            XPTransaction.user_id == user.id,
            XPTransaction.source_type == source_type,
            XPTransaction.source_id == str(source_id),
        )
    )
    if existing is not None or amount <= 0:
        return 0

    transaction = XPTransaction(
        user_id=user.id,
        amount=amount,
        source_type=source_type,
        source_id=str(source_id),
        description=description,
    )
    try:
        with db.begin_nested():
            db.add(transaction)
    except IntegrityError:
        return 0
    return amount


def list_schools(db: Session, user: User) -> list[SchoolWithPaths]:
    language = language_for(user)
    schools = db.scalars(select(School).order_by(School.position, School.id)).all()
    paths = db.scalars(select(LearningPath).order_by(LearningPath.position, LearningPath.id)).all()
    lessons = db.scalars(
        select(Lesson)
        .join(Module, Lesson.module_id == Module.id)
        .join(Course, Module.course_id == Course.id)
        .join(LearningPath, Course.learning_path_id == LearningPath.id)
        .where(Lesson.is_published.is_(True))
    ).all()
    completed = completed_lesson_ids(db, user.id)

    lessons_by_path: dict[int, list[Lesson]] = {}
    for lesson in lessons:
        path_id = lesson.module.course.learning_path_id
        lessons_by_path.setdefault(path_id, []).append(lesson)

    paths_by_school: dict[int, list[LearningPath]] = {}
    for path in paths:
        paths_by_school.setdefault(path.school_id, []).append(path)

    result = []
    for school in schools:
        path_summaries = []
        for path in paths_by_school.get(school.id, []):
            path_lessons = lessons_by_path.get(path.id, [])
            path_summaries.append(
                LearningPathSummary(
                    id=path.id,
                    slug=path.slug,
                    title=translated_field(path, language, "title"),
                    description=translated_field(path, language, "description"),
                    level=translated_field(path, language, "level"),
                    lesson_count=len(path_lessons),
                    completed_count=sum(lesson.id in completed for lesson in path_lessons),
                )
            )
        result.append(
            SchoolWithPaths(
                id=school.id,
                slug=school.slug,
                name=translated_field(school, language, "name"),
                description=translated_field(school, language, "description"),
                position=school.position,
                learning_paths=path_summaries,
            )
        )
    return result


def get_path_detail(db: Session, user: User, slug: str) -> LearningPathDetail | None:
    language = language_for(user)
    path = db.scalar(
        select(LearningPath)
        .options(
            selectinload(LearningPath.school),
            selectinload(LearningPath.courses)
            .selectinload(Course.modules)
            .selectinload(Module.lessons),
        )
        .where(LearningPath.slug == slug)
    )
    if path is None:
        return None

    lessons = [
        lesson
        for course in path.courses
        for module in course.modules
        for lesson in module.lessons
        if lesson.is_published
    ]
    completed = completed_lesson_ids(db, user.id)
    access_by_lesson: dict[int, bool] = {}
    for course in path.courses:
        ordered_lessons = [
            lesson
            for module in sorted(course.modules, key=lambda item: (item.position, item.id))
            for lesson in sorted(
                (lesson for lesson in module.lessons if lesson.is_published),
                key=lambda item: (item.position, item.id),
            )
        ]
        access_by_lesson.update(lesson_access_map(ordered_lessons, completed))
    courses = []
    for course in sorted(path.courses, key=lambda item: item.position):
        modules = []
        for module in sorted(course.modules, key=lambda item: item.position):
            module_lessons = sorted(
                (lesson for lesson in module.lessons if lesson.is_published),
                key=lambda item: item.position,
            )
            modules.append(
                ModuleRead(
                    id=module.id,
                    title=translated_field(module, language, "title"),
                    description=translated_field(module, language, "description"),
                    position=module.position,
                    lessons=[
                        LessonSummary(
                            id=lesson.id,
                            slug=lesson.slug,
                            title=lesson_localization(lesson, language)[0],
                            position=lesson.position,
                            xp_reward=lesson.xp_reward,
                            completed=lesson.id in completed,
                            is_unlocked=access_by_lesson.get(lesson.id, True),
                            locked_reason=(
                                None
                                if access_by_lesson.get(lesson.id, True)
                                else LESSON_LOCKED_MESSAGE
                            ),
                        )
                        for lesson in module_lessons
                    ],
                )
            )
        courses.append(
            CourseRead(
                id=course.id,
                slug=course.slug,
                title=translated_field(course, language, "title"),
                description=translated_field(course, language, "description"),
                position=course.position,
                modules=modules,
            )
        )

    return LearningPathDetail(
        id=path.id,
        slug=path.slug,
        title=translated_field(path, language, "title"),
        description=translated_field(path, language, "description"),
        level=translated_field(path, language, "level"),
        school_name=translated_field(path.school, language, "name"),
        lesson_count=len(lessons),
        completed_count=sum(lesson.id in completed for lesson in lessons),
        courses=courses,
    )


def _public_exercise(exercise: Exercise, language: str) -> ExercisePublic:
    localized = exercise_localization(exercise, language)
    return ExercisePublic(
        id=exercise.id,
        kind=exercise.kind,
        prompt=localized["prompt"],
        options=localized["options"],
        position=exercise.position,
        xp_reward=exercise.xp_reward,
    )


def get_lesson_detail(db: Session, user: User, lesson_id: int) -> LessonDetail | None:
    language = language_for(user)
    lesson = db.scalar(
        select(Lesson)
        .options(selectinload(Lesson.exercises))
        .where(Lesson.id == lesson_id, Lesson.is_published.is_(True))
    )
    if lesson is None:
        return None
    ensure_lesson_unlocked(db, user, lesson)
    completed = db.scalar(
        select(UserProgress.id).where(UserProgress.user_id == user.id, UserProgress.lesson_id == lesson.id)
    ) is not None
    title, content = lesson_localization(lesson, language)
    return LessonDetail(
        id=lesson.id,
        slug=lesson.slug,
        title=title,
        content=content,
        xp_reward=lesson.xp_reward,
        completed=completed,
        exercises=[
            _public_exercise(exercise, language)
            for exercise in sorted(lesson.exercises, key=lambda item: item.position)
        ],
    )


def lesson_exercises_validated(db: Session, user: User, lesson: Lesson) -> bool:
    exercise_ids = {exercise.id for exercise in lesson.exercises}
    if not exercise_ids:
        return False
    correct_ids = set(
        db.scalars(
            select(ExerciseAttempt.exercise_id).where(
                ExerciseAttempt.user_id == user.id,
                ExerciseAttempt.exercise_id.in_(exercise_ids),
                ExerciseAttempt.is_correct.is_(True),
            )
        ).all()
    )
    return correct_ids == exercise_ids


def submit_exercise(db: Session, user: User, exercise_id: int, answer: str) -> ExerciseResult | None:
    language = language_for(user)
    exercise = db.get(Exercise, exercise_id)
    if exercise is None:
        return None
    ensure_lesson_unlocked(db, user, exercise.lesson)

    localized = exercise_localization(exercise, language)
    accepted_answers = {localized["correct_answer"].strip().casefold(), str(exercise.correct_answer).strip().casefold()}
    is_correct = answer.strip().casefold() in accepted_answers
    db.add(
        ExerciseAttempt(
            user_id=user.id,
            exercise_id=exercise.id,
            answer=answer,
            is_correct=is_correct,
        )
    )
    xp_awarded = 0
    if is_correct:
        xp_awarded = award_xp(
            db,
            user,
            exercise.xp_reward,
            "exercise",
            exercise.id,
            f"Exercice réussi : {localized['prompt'][:80]}",
        )
    db.commit()
    lesson_completion = None
    if is_correct and lesson_exercises_validated(db, user, exercise.lesson):
        lesson_completion = complete_lesson(db, user, exercise.lesson_id)
    return ExerciseResult(
        exercise_id=exercise.id,
        is_correct=is_correct,
        explanation=localized["explanation"],
        correct_answer=localized["correct_answer"],
        xp_awarded=xp_awarded,
        total_xp=total_xp(db, user.id),
        lesson_completion=lesson_completion,
    )


def complete_lesson(db: Session, user: User, lesson_id: int) -> LessonCompleteResult | None:
    lesson = db.scalar(select(Lesson).where(Lesson.id == lesson_id, Lesson.is_published.is_(True)))
    if lesson is None:
        return None
    ensure_lesson_unlocked(db, user, lesson)
    if not lesson_exercises_validated(db, user, lesson):
        raise LessonCompletionNotReady("All exercises must be correct before completing the lesson")

    progress = db.scalar(
        select(UserProgress).where(UserProgress.user_id == user.id, UserProgress.lesson_id == lesson.id)
    )
    xp_awarded = 0
    if progress is None:
        db.add(UserProgress(user_id=user.id, lesson_id=lesson.id, score=0))
        xp_awarded = award_xp(
            db,
            user,
            lesson.xp_reward,
            "lesson",
            lesson.id,
            f"Leçon terminée : {lesson.title}",
        )
        db.commit()

    completed_lessons = len(completed_lesson_ids(db, user.id))
    return LessonCompleteResult(
        lesson_id=lesson.id,
        completed=True,
        xp_awarded=xp_awarded,
        total_xp=total_xp(db, user.id),
        completed_lessons=completed_lessons,
    )


def get_progress_summary(db: Session, user: User) -> ProgressSummary:
    total_lessons = db.scalar(select(func.count(Lesson.id)).where(Lesson.is_published.is_(True))) or 0
    completed_lessons = len(completed_lesson_ids(db, user.id))
    last_completed_at = db.scalar(
        select(func.max(UserProgress.completed_at)).where(UserProgress.user_id == user.id)
    )
    completion_rate = round((completed_lessons / total_lessons) * 100, 1) if total_lessons else 0.0
    return ProgressSummary(
        total_xp=total_xp(db, user.id),
        completed_lessons=completed_lessons,
        total_lessons=total_lessons,
        completion_rate=completion_rate,
        last_completed_at=last_completed_at,
    )
