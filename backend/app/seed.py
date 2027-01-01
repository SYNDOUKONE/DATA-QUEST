import re
import unicodedata

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.catalog_data import SCHOOL_SPECS
from app.config import settings
from app.course_content import CATALOG_EN, build_lesson_payload
from app.gamification_seed import seed_gamification
from app.practice_seed import seed_practice_content
from app.subscription_seed import seed_subscription_plans
from app.models import Course, Exercise, Lesson, LearningPath, Module, School, User


DETAILED_LESSONS = {
    "Variables": {
        "slug": "python-variables-types",
        "title": "Variables et types de données",
        "content": [
            {"type": "heading", "text": "Objectif"},
            {"type": "paragraph", "text": "Une variable donne un nom à une valeur. Python déduit son type à partir de la valeur affectée."},
            {"type": "code", "language": "python", "text": "age = 20\nprice = 9.99\nname = \"QUESTY\"\nprint(type(age))"},
            {"type": "paragraph", "text": "Ici, age est un int, price un float et name une str. Les types déterminent les opérations possibles."},
        ],
        "exercises": [
            {
                "kind": "single_choice",
                "prompt": "Quel type Python a la variable `age = 20` ?",
                "options": ["str", "int", "float", "bool"],
                "correct_answer": "int",
                "explanation": "20 est un entier littéral ; Python affecte donc le type int.",
            },
            {
                "kind": "true_false",
                "prompt": "La variable `price = 9.99` contient un flottant.",
                "options": ["Vrai", "Faux"],
                "correct_answer": "Vrai",
                "explanation": "Un nombre avec une partie décimale est représenté par un float.",
            },
        ],
    },
    "Loops": {
        "slug": "python-condition-boucles",
        "title": "Conditions et boucles",
        "content": [
            {"type": "heading", "text": "Répéter sans se répéter"},
            {"type": "paragraph", "text": "Un if exécute un bloc seulement si une condition est vraie. Une boucle for répète une action pour chaque élément."},
            {"type": "code", "language": "python", "text": "for number in range(3):\n    print(number)"},
            {"type": "paragraph", "text": "range(3) produit les valeurs 0, 1 et 2. L’indentation Python délimite le bloc de la boucle."},
        ],
        "exercises": [
            {
                "kind": "single_choice",
                "prompt": "Que affiche `for i in range(3): print(i)` ?",
                "options": ["0 1 2", "1 2 3", "0 1 2 3", "3"],
                "correct_answer": "0 1 2",
                "explanation": "range(3) s’arrête avant 3 et commence à 0.",
            },
            {
                "kind": "fill_blank",
                "prompt": "Complétez la condition pour vérifier que age est supérieur ou égal à 18 : `if age ___ 18:`.",
                "options": None,
                "correct_answer": ">=",
                "explanation": "L’opérateur >= signifie supérieur ou égal à.",
            },
        ],
    },
    "Lists": {
        "slug": "python-listes-dictionnaires",
        "title": "Listes et dictionnaires",
        "content": [
            {"type": "heading", "text": "Stocker plusieurs valeurs"},
            {"type": "paragraph", "text": "Une liste conserve une séquence ordonnée. Un dictionnaire associe des clés à des valeurs."},
            {"type": "code", "language": "python", "text": "fruits = [\"pomme\", \"banane\"]\nuser = {\"name\": \"Ada\", \"age\": 30}\nprint(fruits[0])\nprint(user[\"name\"])"},
            {"type": "paragraph", "text": "Les index de liste commencent à 0. Les dictionnaires utilisent des clés, pas des positions numériques."},
        ],
        "exercises": [
            {
                "kind": "single_choice",
                "prompt": "Que vaut `fruits[0]` avec `fruits = [\"pomme\", \"banane\"]` ?",
                "options": ["banane", "pomme", "0", "fruits"],
                "correct_answer": "pomme",
                "explanation": "Le premier élément d’une liste Python a l’index 0.",
            },
            {
                "kind": "true_false",
                "prompt": "Avec `user = {\"name\": \"Ada\"}`, l’expression `user[\"name\"]` retourne \"Ada\".",
                "options": ["Vrai", "Faux"],
                "correct_answer": "Vrai",
                "explanation": "On accède à une valeur de dictionnaire avec sa clé entre crochets.",
            },
        ],
    },
}


def slugify(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", normalized.lower()).strip("-")


def generated_content(spec: dict, module_title: str) -> list[dict]:
    return [
        {"type": "heading", "text": module_title},
        {
            "type": "paragraph",
            "text": f"Découvrez {module_title} dans {spec['name']} : comprenez le concept, observez un exemple guidé puis mettez-le en pratique.",
        },
        {"type": "code", "language": spec["example_language"], "text": spec["example"]},
        {
            "type": "paragraph",
            "text": f"Objectif du module : utiliser {module_title} avec confiance et relier la notion aux projets Data & AI.",
        },
    ]


def generated_exercise(spec: dict, module_title: str) -> dict:
    correct = "Comprendre le concept avec un exemple guidé"
    return {
        "kind": "single_choice",
        "prompt": f"Quelle est la meilleure approche pour commencer le module {module_title} ?",
        "options": [
            correct,
            "Passer directement à la certification",
            "Ignorer les prérequis",
            "Copier une solution sans la comprendre",
        ],
        "correct_answer": correct,
        "explanation": f"Dans {spec['name']}, une compréhension guidée suivie d’une pratique facilite la progression.",
    }


def _translation_values(data: dict) -> dict:
    return {
        "kind": data["kind"],
        "prompt": data["prompt"],
        "options": data["options"],
        "correct_answer": data["correct_answer"],
        "explanation": data["explanation"],
    }


def _set_translation(record, language: str, values: dict, attribute: str = "translations") -> None:
    translations = dict(getattr(record, attribute, None) or {})
    translations[language] = {**translations.get(language, {}), **values}
    setattr(record, attribute, translations)


def _set_exercise(exercise: Exercise, data: dict, include_base: bool = True) -> None:
    if include_base:
        exercise.kind = data["fr"]["kind"]
        exercise.prompt = data["fr"]["prompt"]
        exercise.options = data["fr"]["options"]
        exercise.correct_answer = data["fr"]["correct_answer"]
        exercise.explanation = data["fr"]["explanation"]
    _set_translation(exercise, "en", _translation_values(data["en"]))


def _new_exercise(lesson: Lesson, data: dict, position: int) -> Exercise:
    exercise = Exercise(
        lesson_id=lesson.id,
        kind=data["fr"]["kind"],
        prompt=data["fr"]["prompt"],
        options=data["fr"]["options"],
        correct_answer=data["fr"]["correct_answer"],
        explanation=data["fr"]["explanation"],
        position=position,
        xp_reward=20,
    )
    _set_translation(exercise, "en", _translation_values(data["en"]))
    return exercise


def _ensure_exercises(db: Session, lesson: Lesson, payload: dict, legacy_exercises: list[dict], replace_legacy: bool) -> None:
    existing = db.scalars(
        select(Exercise).where(Exercise.lesson_id == lesson.id).order_by(Exercise.position, Exercise.id)
    ).all()
    replaced_ids = set()
    if replace_legacy:
        for index, legacy in enumerate(legacy_exercises):
            exercise = next(
                (
                    item
                    for item in existing
                    if item.id not in replaced_ids
                    and item.position == index + 1
                    and item.prompt == legacy["prompt"]
                ),
                None,
            )
            if exercise is not None:
                _set_exercise(exercise, payload["exercises"][index])
                replaced_ids.add(exercise.id)

    for data in payload["exercises"]:
        match = next(
            (
                item
                for item in existing
                if item.prompt in {data["fr"]["prompt"], data["en"]["prompt"]}
                or ((item.translations or {}).get("en", {}).get("prompt") == data["en"]["prompt"])
            ),
            None,
        )
        if match is not None:
            if replace_legacy or not (match.translations or {}).get("en"):
                _set_translation(match, "en", _translation_values(data["en"]))
            continue
        position = max((item.position for item in existing), default=0) + 1
        exercise = _new_exercise(lesson, data, position)
        db.add(exercise)
        existing.append(exercise)


def _ensure_lesson(db: Session, spec: dict, module: Module, module_title: str) -> None:
    detailed = DETAILED_LESSONS.get(module_title) if spec["slug"] == "python-academy" else None
    payload = build_lesson_payload(spec, module_title, detailed)
    legacy_content = detailed["content"] if detailed else generated_content(spec, module_title)
    legacy_exercises = detailed["exercises"] if detailed else [generated_exercise(spec, module_title)]
    lesson = db.scalar(select(Lesson).where(Lesson.slug == payload["slug"]))

    if lesson is None:
        lesson = Lesson(
            module_id=module.id,
            slug=payload["slug"],
            title=payload["title"],
            content=payload["content"],
            content_translations=payload["content_translations"],
            position=1,
            xp_reward=10,
            is_published=True,
        )
        db.add(lesson)
        db.flush()
        for position, data in enumerate(payload["exercises"], start=1):
            db.add(_new_exercise(lesson, data, position))
        return

    is_legacy = lesson.content == legacy_content
    is_current = lesson.content == payload["content"]
    is_empty = not lesson.content
    if is_legacy or is_current or is_empty:
        lesson.title = payload["title"]
        lesson.content = payload["content"]
        if is_legacy or not (lesson.content_translations or {}).get("en"):
            lesson.content_translations = {
                **(lesson.content_translations or {}),
                "en": payload["content_translations"]["en"],
            }
        _ensure_exercises(db, lesson, payload, legacy_exercises, replace_legacy=is_legacy)


def ensure_school(db: Session, spec: dict) -> None:
    english = CATALOG_EN[spec["slug"]]
    school = db.scalar(select(School).where(School.slug == spec["slug"]))
    if school is None:
        school = School(slug=spec["slug"], name=spec["name"], description=spec["description"], position=SCHOOL_SPECS.index(spec) + 1)
        db.add(school)
        db.flush()
    _set_translation(school, "en", {"name": english["name"], "description": english["description"]})

    learning_path = db.scalar(select(LearningPath).where(LearningPath.slug == spec["path_slug"]))
    if learning_path is None:
        learning_path = LearningPath(
            school_id=school.id,
            slug=spec["path_slug"],
            title=spec["path_title"],
            description=spec["description"],
            level="Débutant",
            position=1,
        )
        db.add(learning_path)
        db.flush()
    _set_translation(
        learning_path,
        "en",
        {"title": english["path_title"], "description": english["path_description"], "level": "Beginner"},
    )

    course = db.scalar(select(Course).where(Course.slug == spec["course_slug"]))
    if course is None:
        course = Course(
            learning_path_id=learning_path.id,
            slug=spec["course_slug"],
            title=spec["path_title"],
            description=spec["description"],
            position=1,
        )
        db.add(course)
        db.flush()
    _set_translation(
        course,
        "en",
        {"title": english["path_title"], "description": english["path_description"]},
    )

    for position, module_title in enumerate(spec["modules"], start=1):
        module = db.scalar(
            select(Module).where(Module.course_id == course.id, Module.title == module_title)
        )
        if module is None:
            module = Module(
                course_id=course.id,
                title=module_title,
                description=f"Module {module_title} de {spec['name']}.",
                position=position,
            )
            db.add(module)
            db.flush()
        _set_translation(
            module,
            "en",
            {"title": module_title, "description": f"Module {module_title} in {english['name']}."},
        )
        _ensure_lesson(db, spec, module, module_title)


def seed_database(db: Session) -> None:
    for spec in SCHOOL_SPECS:
        ensure_school(db, spec)
    seed_gamification(db)
    seed_subscription_plans(db)
    seed_practice_content(db)
    if settings.bootstrap_super_admin_email:
        administrator = db.scalar(select(User).where(User.email == settings.bootstrap_super_admin_email))
        if administrator is not None:
            administrator.role = "super_admin"
    db.commit()
