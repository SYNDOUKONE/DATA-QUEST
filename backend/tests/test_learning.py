from sqlalchemy import select

from app.database import SessionLocal
from app.models import Exercise, ExerciseAttempt, User, UserProgress


def auth_headers(client):
    client.post(
        "/api/auth/register",
        json={"email": "python@example.com", "username": "python_learner", "password": "password123"},
    )
    login = client.post(
        "/api/auth/login",
        json={"email": "python@example.com", "password": "password123"},
    )
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def first_lesson(client, headers):
    path = client.get("/api/learning/paths/python-fondamentaux", headers=headers).json()
    lesson = path["courses"][0]["modules"][0]["lessons"][0]
    return path, client.get(f"/api/learning/lessons/{lesson['id']}", headers=headers).json()


def mark_lessons_completed(lesson_ids):
    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.email == "python@example.com"))
        completed = set(
            db.scalars(select(UserProgress.lesson_id).where(UserProgress.user_id == user.id)).all()
        )
        db.add_all(
            UserProgress(user_id=user.id, lesson_id=lesson_id, score=100)
            for lesson_id in set(lesson_ids) - completed
        )
        db.commit()


def validate_first_lesson(client, headers, lesson):
    completion = None
    for exercise, answer in zip(lesson["exercises"], ["int", "Vrai", "print()", "def", "Vrai"]):
        response = client.post(
            f"/api/learning/exercises/{exercise['id']}/submit",
            headers=headers,
            json={"answer": answer},
        )
        assert response.status_code == 200
        completion = response.json()["lesson_completion"]
    return completion


def test_python_path_and_lesson_hide_corrections(client):
    headers = auth_headers(client)

    schools = client.get("/api/learning/schools", headers=headers)
    assert schools.status_code == 200
    assert schools.json()[0]["slug"] == "python-academy"
    assert len(schools.json()) == 8
    assert schools.json()[0]["learning_paths"][0]["lesson_count"] == 16

    path, lesson = first_lesson(client, headers)
    assert path["lesson_count"] == 16
    assert lesson["title"] == "Variables et types de données"
    assert len(lesson["exercises"]) == 5
    assert all("correct_answer" not in exercise for exercise in lesson["exercises"])
    assert all("explanation" not in exercise for exercise in lesson["exercises"])


def test_quiz_correction_and_xp_are_idempotent(client):
    headers = auth_headers(client)
    _, lesson = first_lesson(client, headers)
    exercise = lesson["exercises"][0]

    wrong = client.post(
        f"/api/learning/exercises/{exercise['id']}/submit",
        headers=headers,
        json={"answer": "str"},
    )
    assert wrong.status_code == 200
    assert wrong.json()["is_correct"] is False
    assert wrong.json()["xp_awarded"] == 0

    correct = client.post(
        f"/api/learning/exercises/{exercise['id']}/submit",
        headers=headers,
        json={"answer": "int"},
    )
    assert correct.status_code == 200
    assert correct.json()["is_correct"] is True
    assert correct.json()["xp_awarded"] == 20
    assert correct.json()["correct_answer"] == "int"

    repeated = client.post(
        f"/api/learning/exercises/{exercise['id']}/submit",
        headers=headers,
        json={"answer": "int"},
    )
    assert repeated.json()["xp_awarded"] == 0
    assert repeated.json()["total_xp"] == correct.json()["total_xp"]


def test_lesson_completion_requires_all_exercises_and_is_idempotent(client):
    headers = auth_headers(client)
    _, lesson = first_lesson(client, headers)

    manual = client.post(f"/api/learning/lessons/{lesson['id']}/complete", headers=headers)
    assert manual.status_code == 409

    first_exercise = lesson["exercises"][0]
    client.post(
        f"/api/learning/exercises/{first_exercise['id']}/submit",
        headers=headers,
        json={"answer": "str"},
    )
    still_locked = client.post(f"/api/learning/lessons/{lesson['id']}/complete", headers=headers)
    assert still_locked.status_code == 409

    completion = validate_first_lesson(client, headers, lesson)
    assert completion["completed"] is True
    assert completion["xp_awarded"] == 10
    assert completion["completed_lessons"] == 1
    assert completion["total_xp"] == 110

    repeated = client.post(f"/api/learning/lessons/{lesson['id']}/complete", headers=headers)
    assert repeated.status_code == 200
    assert repeated.json()["xp_awarded"] == 0
    assert repeated.json()["total_xp"] == completion["total_xp"]

    progress = client.get("/api/learning/progress", headers=headers)
    assert progress.status_code == 200
    assert progress.json()["total_xp"] == 110
    assert progress.json()["completed_lessons"] == 1
    assert progress.json()["total_lessons"] == 113
    assert progress.json()["completion_rate"] == round(100 / 113, 1)


def test_completion_backfills_missing_lesson_xp(client):
    headers = auth_headers(client)
    _, lesson = first_lesson(client, headers)

    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.email == "python@example.com"))
        db.add(UserProgress(user_id=user.id, lesson_id=lesson["id"], score=100))
        db.add_all(
            ExerciseAttempt(
                user_id=user.id,
                exercise_id=exercise["id"],
                answer="correct",
                is_correct=True,
            )
            for exercise in lesson["exercises"]
        )
        db.commit()

    response = client.post(f"/api/learning/lessons/{lesson['id']}/complete", headers=headers)
    assert response.status_code == 200
    assert response.json()["xp_awarded"] == lesson["xp_reward"]
    assert response.json()["total_xp"] == lesson["xp_reward"]

    repeated = client.post(f"/api/learning/lessons/{lesson['id']}/complete", headers=headers)
    assert repeated.status_code == 200
    assert repeated.json()["xp_awarded"] == 0
    assert repeated.json()["total_xp"] == lesson["xp_reward"]


def test_next_lesson_stays_locked_until_previous_is_completed(client):
    headers = auth_headers(client)
    path = client.get("/api/learning/paths/python-fondamentaux", headers=headers).json()
    course = path["courses"][0]
    lessons = [lesson for module in course["modules"] for lesson in module["lessons"]]
    first, second = lessons[:2]

    assert first["is_unlocked"] is True
    assert second["is_unlocked"] is False
    assert second["locked_reason"]
    assert client.get(f"/api/learning/lessons/{second['id']}", headers=headers).status_code == 403

    with SessionLocal() as db:
        locked_exercise = db.scalar(select(Exercise).where(Exercise.lesson_id == second["id"]))
        locked_exercise_id = locked_exercise.id
    assert client.post(
        f"/api/learning/exercises/{locked_exercise_id}/submit",
        headers=headers,
        json={"answer": "locked"},
    ).status_code == 403
    assert client.post(f"/api/learning/lessons/{second['id']}/complete", headers=headers).status_code == 403

    first_detail = client.get(f"/api/learning/lessons/{first['id']}", headers=headers).json()
    validate_first_lesson(client, headers, first_detail)

    updated_path = client.get("/api/learning/paths/python-fondamentaux", headers=headers).json()
    updated_course = updated_path["courses"][0]
    updated_lessons = [lesson for module in updated_course["modules"] for lesson in module["lessons"]]
    assert updated_lessons[1]["is_unlocked"] is True
    assert updated_lessons[1]["locked_reason"] is None
    assert client.get(f"/api/learning/lessons/{second['id']}", headers=headers).status_code == 200


def test_learning_endpoints_require_authentication(client):
    assert client.get("/api/learning/schools").status_code == 401
    assert client.get("/api/learning/progress").status_code == 401
