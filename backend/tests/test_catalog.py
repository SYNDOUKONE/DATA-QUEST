from sqlalchemy import func, select

from app.catalog_data import SCHOOL_SPECS
from app.database import SessionLocal
from app.models import Exercise, Lesson
from app.module_examples import MODULE_EXAMPLES
from app.seed import seed_database
from tests.test_learning import auth_headers, mark_lessons_completed


def test_complete_part4_catalog_is_published(client):
    headers = auth_headers(client)
    response = client.get("/api/learning/schools", headers=headers)
    assert response.status_code == 200
    schools = {school["slug"]: school for school in response.json()}
    assert set(schools) == {spec["slug"] for spec in SCHOOL_SPECS}

    for spec in SCHOOL_SPECS:
        assert len(MODULE_EXAMPLES[spec["slug"]]) == len(spec["modules"])
        path_response = client.get(f"/api/learning/paths/{spec['path_slug']}", headers=headers)
        assert path_response.status_code == 200
        path = path_response.json()
        mark_lessons_completed(
            lesson["id"]
            for course in path["courses"]
            for module in course["modules"]
            for lesson in module["lessons"]
        )
        modules = [module for course in path["courses"] for module in course["modules"]]
        assert [module["title"] for module in modules] == spec["modules"]
        assert path["lesson_count"] == len(spec["modules"])
        assert all(module["lessons"] for module in modules)

        for module in modules:
            for lesson_summary in module["lessons"]:
                lesson_response = client.get(f"/api/learning/lessons/{lesson_summary['id']}", headers=headers)
                assert lesson_response.status_code == 200
                lesson = lesson_response.json()
                assert len(lesson["content"]) >= 4
                assert len(lesson["exercises"]) >= 5
                assert all("correct_answer" not in exercise for exercise in lesson["exercises"])
                assert all("explanation" not in exercise for exercise in lesson["exercises"])


def test_seed_is_idempotent_and_preserves_custom_exercises(client):
    headers = auth_headers(client)
    path = client.get("/api/learning/paths/python-fondamentaux", headers=headers).json()
    lesson_id = path["courses"][0]["modules"][0]["lessons"][0]["id"]

    with SessionLocal() as db:
        custom = Exercise(
            lesson_id=lesson_id,
            kind="fill_blank",
            prompt="Question personnalisée à conserver",
            options=None,
            correct_answer="réponse",
            explanation="Explication personnalisée",
            position=99,
            xp_reward=20,
        )
        db.add(custom)
        db.commit()
        custom_id = custom.id
        before = (
            db.scalar(select(func.count(Lesson.id))) or 0,
            db.scalar(select(func.count(Exercise.id))) or 0,
        )
        seed_database(db)
        after = (
            db.scalar(select(func.count(Lesson.id))) or 0,
            db.scalar(select(func.count(Exercise.id))) or 0,
        )
        assert after == before
        assert db.get(Exercise, custom_id) is not None
