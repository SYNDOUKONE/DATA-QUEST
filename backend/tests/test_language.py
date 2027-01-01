from tests.test_learning import auth_headers, mark_lessons_completed


def test_language_preference_localizes_catalog_and_lesson(client):
    headers = auth_headers(client)
    path = client.get("/api/learning/paths/python-fondamentaux", headers=headers).json()
    lessons = path["courses"][0]["modules"][0]["lessons"]
    lesson_id = lessons[0]["id"]

    assert client.get(f"/api/learning/lessons/{lesson_id}", headers=headers).json()["title"] == "Variables et types de données"

    updated = client.patch("/api/profile/language", headers=headers, json={"language": "en"})
    assert updated.status_code == 200
    assert updated.json()["language"] == "en"

    english_path = client.get("/api/learning/paths/python-fondamentaux", headers=headers).json()
    assert english_path["title"] == "Python: the fundamentals"
    assert english_path["level"] == "Beginner"
    english_lesson = client.get(f"/api/learning/lessons/{lesson_id}", headers=headers).json()
    assert english_lesson["title"] == "Variables and data types"
    assert english_lesson["exercises"][0]["prompt"] == "What Python type does the variable `age = 20` have?"

    mark_lessons_completed(
        lesson["id"]
        for course in english_path["courses"]
        for module in course["modules"]
        for lesson in module["lessons"]
    )
    lists_module = english_path["courses"][0]["modules"][2]
    lists_lesson_id = lists_module["lessons"][0]["id"]
    lists_lesson = client.get(f"/api/learning/lessons/{lists_lesson_id}", headers=headers).json()
    answer = client.post(
        f"/api/learning/exercises/{lists_lesson['exercises'][0]['id']}/submit",
        headers=headers,
        json={"answer": "apple"},
    )
    assert answer.status_code == 200
    assert answer.json()["is_correct"] is True
    assert answer.json()["correct_answer"] == "apple"


def test_language_validation_and_authentication(client):
    headers = auth_headers(client)
    invalid = client.patch("/api/profile/language", headers=headers, json={"language": "de"})
    assert invalid.status_code == 422
    assert client.patch("/api/profile/language", json={"language": "en"}).status_code == 401
