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
    assert len(lesson["exercises"]) == 2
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


def test_lesson_completion_and_progress_are_idempotent(client):
    headers = auth_headers(client)
    _, lesson = first_lesson(client, headers)

    first = client.post(f"/api/learning/lessons/{lesson['id']}/complete", headers=headers)
    assert first.status_code == 200
    assert first.json()["xp_awarded"] == 10
    assert first.json()["completed_lessons"] == 1

    repeated = client.post(f"/api/learning/lessons/{lesson['id']}/complete", headers=headers)
    assert repeated.json()["xp_awarded"] == 0
    assert repeated.json()["total_xp"] == first.json()["total_xp"]

    progress = client.get("/api/learning/progress", headers=headers)
    assert progress.status_code == 200
    assert progress.json()["total_xp"] == 10
    assert progress.json()["completed_lessons"] == 1
    assert progress.json()["total_lessons"] == 113
    assert progress.json()["completion_rate"] == round(100 / 113, 1)


def test_learning_endpoints_require_authentication(client):
    assert client.get("/api/learning/schools").status_code == 401
    assert client.get("/api/learning/progress").status_code == 401
