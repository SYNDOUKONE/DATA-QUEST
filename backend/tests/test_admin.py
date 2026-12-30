from sqlalchemy import select

from app.database import SessionLocal
from app.models import User
from tests.test_learning import auth_headers


def set_role(email, role):
    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.email == email))
        user.role = role
        db.commit()


def lesson_for_user(client, headers):
    path = client.get("/api/learning/paths/python-fondamentaux", headers=headers).json()
    lesson_id = path["courses"][0]["modules"][0]["lessons"][0]["id"]
    return client.get(f"/api/learning/lessons/{lesson_id}", headers=headers).json()


def test_student_cannot_access_admin(client):
    headers = auth_headers(client)
    assert client.get("/api/admin/overview", headers=headers).status_code == 403


def test_admin_announcements_and_audit_logs(client):
    headers = auth_headers(client)
    set_role("python@example.com", "administrator")

    overview = client.get("/api/admin/overview", headers=headers)
    assert overview.status_code == 200
    assert overview.json()["schools_count"] == 8

    created = client.post(
        "/api/admin/announcements",
        headers=headers,
        json={"title": "Bienvenue", "content": "Nouvelle phase disponible", "is_published": True},
    )
    assert created.status_code == 201

    public = client.get("/api/announcements")
    assert public.status_code == 200
    assert public.json()[0]["title"] == "Bienvenue"

    logs = client.get("/api/admin/audit-logs", headers=headers)
    assert logs.status_code == 200
    assert any(log["action"] == "announcement.created" for log in logs.json())


def test_super_admin_manages_roles(client):
    headers = auth_headers(client)
    set_role("python@example.com", "super_admin")
    client.post(
        "/api/auth/register",
        json={"email": "student@example.com", "username": "student", "password": "password123"},
    )

    with SessionLocal() as db:
        student = db.scalar(select(User).where(User.email == "student@example.com"))
        response = client.patch(f"/api/admin/users/{student.id}", headers=headers, json={"role": "instructor"})
        assert response.status_code == 200
        assert response.json()["role"] == "instructor"

    student_login = client.post("/api/auth/login", json={"email": "student@example.com", "password": "password123"})
    student_headers = {"Authorization": f"Bearer {student_login.json()['access_token']}"}
    assert client.get("/api/admin/schools", headers=student_headers).status_code == 200
    assert client.get("/api/admin/users", headers=student_headers).status_code == 403


def test_content_manager_creates_and_edits_exercise(client):
    headers = auth_headers(client)
    set_role("python@example.com", "instructor")
    lesson = lesson_for_user(client, headers)

    created = client.post(
        "/api/admin/exercises",
        headers=headers,
        json={
            "lesson_id": lesson["id"],
            "kind": "true_false",
            "prompt": "Python utilise l’index 0 ?",
            "options": ["Vrai", "Faux"],
            "correct_answer": "Vrai",
            "explanation": "Les index commencent à zéro.",
        },
    )
    assert created.status_code == 201
    exercise_id = created.json()["id"]

    updated = client.patch(
        f"/api/admin/exercises/{exercise_id}",
        headers=headers,
        json={"explanation": "Correction mise à jour."},
    )
    assert updated.status_code == 200


def test_report_workflow(client):
    headers = auth_headers(client)
    report = client.post("/api/reports", headers=headers, json={"reason": "Exercice incorrect"})
    assert report.status_code == 201

    set_role("python@example.com", "administrator")
    reports = client.get("/api/admin/reports", headers=headers)
    assert reports.status_code == 200
    report_id = reports.json()[0]["id"]

    updated = client.patch(f"/api/admin/reports/{report_id}", headers=headers, json={"status": "reviewed"})
    assert updated.status_code == 200
    assert updated.json()["status"] == "reviewed"
