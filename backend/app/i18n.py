from typing import Any

SUPPORTED_LANGUAGES = {"fr", "en"}


def language_for(user: Any) -> str:
    language = getattr(user, "language", "fr")
    return language if language in SUPPORTED_LANGUAGES else "fr"


def translated_field(record: Any, language: str, field: str, translations_attribute: str = "translations") -> Any:
    fallback = getattr(record, field)
    if language == "fr":
        return fallback
    translations = getattr(record, translations_attribute, None) or {}
    localized = translations.get(language, {})
    return localized.get(field, fallback)


def lesson_localization(lesson: Any, language: str) -> tuple[str, list[dict]]:
    if language == "fr":
        return lesson.title, lesson.content
    translations = getattr(lesson, "content_translations", None) or {}
    localized = translations.get(language, {})
    return localized.get("title", lesson.title), localized.get("content", lesson.content)


def exercise_localization(exercise: Any, language: str) -> dict[str, Any]:
    localized = {
        "prompt": exercise.prompt,
        "options": exercise.options,
        "correct_answer": str(exercise.correct_answer),
        "explanation": exercise.explanation,
    }
    if language == "fr":
        return localized
    translations = getattr(exercise, "translations", None) or {}
    translated = translations.get(language, {})
    for field in ("prompt", "options", "correct_answer", "explanation"):
        if field in translated:
            localized[field] = translated[field]
    localized["correct_answer"] = str(localized["correct_answer"])
    return localized
