import pytest
from sqlalchemy import select

from app.database import SessionLocal
from app.main import app
from app.models import (
    Assessment,
    AssessmentAttempt,
    Course,
    LearningPath,
    Lesson,
    Module,
    Project,
    ProjectSubmission,
    User,
    UserProgress,
)
from app.practice.deps import get_code_executor
from app.practice.executor import ExecutionResult
from tests.test_admin import set_role
from tests.test_learning import auth_headers


def complete_project_modules(project_id: int) -> None:
    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.email == "python@example.com"))
        project = db.get(Project, project_id)
        for module_id in project.module_ids:
            lessons = db.scalars(select(Lesson).where(Lesson.module_id == module_id)).all()
            for lesson in lessons:
                existing = db.scalar(
                    select(UserProgress).where(UserProgress.user_id == user.id, UserProgress.lesson_id == lesson.id)
                )
                if existing is None:
                    db.add(UserProgress(user_id=user.id, lesson_id=lesson.id, score=100))
        db.commit()


class FakeExecutor:
    def __init__(self):
        self.calls = []

    async def execute(self, language, code):
        self.calls.append((language, code))
        return ExecutionResult(exit_code=0, stdout="execution ok", stderr="", duration_ms=12)


@pytest.fixture
def fake_executor():
    executor = FakeExecutor()
    app.dependency_overrides[get_code_executor] = lambda: executor
    yield executor
    app.dependency_overrides.clear()


def test_code_execution_uses_isolated_executor(client, fake_executor):
    headers = auth_headers(client)
    response = client.post(
        "/api/practice/execute",
        headers=headers,
        json={"language": "python", "code": "print('hello')"},
    )
    assert response.status_code == 200
    assert response.json()["stdout"] == "execution ok"
    assert fake_executor.calls == [("python", "print('hello')")]


def test_code_execution_status_explains_configuration(client, monkeypatch):
    monkeypatch.setattr("app.routers.practice.settings.code_execution_enabled", False)
    headers = auth_headers(client)
    response = client.get("/api/practice/status", headers=headers)
    assert response.status_code == 200
    assert response.json()["enabled"] is False
    assert response.json()["docker_required"] is True


def test_code_execution_is_unavailable_by_default(client):
    headers = auth_headers(client)
    response = client.post(
        "/api/practice/execute",
        headers=headers,
        json={"language": "python", "code": "print('hello')"},
    )
    assert response.status_code == 503


def test_projects_are_locked_until_related_modules_are_completed(client):
    headers = auth_headers(client)
    projects = client.get("/api/projects", headers=headers).json()
    locked = next(project for project in projects if not project["is_unlocked"])

    assert locked["instructions"] == ""
    assert locked["objectives"] == []
    assert locked["required_modules"]
    detail = client.get(f"/api/projects/{locked['slug']}", headers=headers)
    assert detail.status_code == 403
    submission = client.post(
        f"/api/projects/{locked['id']}/submit",
        headers=headers,
        json={"content": "Tentative avant débloquage"},
    )
    assert submission.status_code == 403


def test_project_submission_and_admin_review(client):
    headers = auth_headers(client)
    projects = client.get("/api/projects", headers=headers).json()
    assert len(projects) >= 4
    project = projects[0]
    complete_project_modules(project["id"])

    submission = client.post(
        f"/api/projects/{project['id']}/submit",
        headers=headers,
        json={"content": "Mon pipeline Python complet"},
    )
    assert submission.status_code == 201
    assert submission.json()["status"] == "pending"

    set_role("python@example.com", "administrator")
    reviewed = client.patch(
        f"/api/admin/project-submissions/{submission.json()['id']}",
        headers=headers,
        json={"status": "approved"},
    )
    assert reviewed.status_code == 200
    assert reviewed.json()["status"] == "approved"

    submissions = client.get("/api/project-submissions", headers=headers).json()
    assert submissions[0]["status"] == "approved"


def test_assessment_hides_answers_and_grades(client):
    headers = auth_headers(client)
    path = client.get("/api/learning/paths/python-fondamentaux", headers=headers).json()
    assessments = client.get("/api/assessments", headers=headers, params={"learning_path_id": path["id"]}).json()
    assert assessments
    assessment = assessments[0]
    assert all("correct_answer" not in question for question in assessment["questions"])

    answers = {question["id"]: "int" if question["id"] == "q1" else "0" for question in assessment["questions"]}
    result = client.post(
        f"/api/assessments/{assessment['id']}/attempt",
        headers=headers,
        json={"answers": answers},
    )
    assert result.status_code == 200
    assert result.json()["score"] == 100
    assert result.json()["passed"] is True
    assert result.json()["corrections"][0]["correct_answer"] == "int"


def test_certificate_requires_module_completion(client):
    headers = auth_headers(client)
    path = client.get("/api/learning/paths/python-fondamentaux", headers=headers).json()
    response = client.post("/api/certificates/issue", headers=headers, json={"learning_path_id": path["id"]})
    assert response.status_code == 400
    assert response.json()["detail"] == "Module completion required"


def test_certificate_issue_verification_and_pdf(client):
    headers = auth_headers(client)
    path = client.get("/api/learning/paths/python-fondamentaux", headers=headers).json()

    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.email == "python@example.com"))
        lessons = db.scalars(
            select(Lesson)
            .join(Module, Lesson.module_id == Module.id)
            .join(Course, Module.course_id == Course.id)
            .where(Course.learning_path_id == path["id"])
        ).all()
        for lesson in lessons:
            db.add(UserProgress(user_id=user.id, lesson_id=lesson.id, score=100))
        assessment = db.scalar(select(Assessment).where(Assessment.learning_path_id == path["id"]))
        db.add(AssessmentAttempt(user_id=user.id, assessment_id=assessment.id, score=100, passed=True))
        project = db.scalar(select(Project).where(Project.slug == "python-data-cleaning"))
        db.add(ProjectSubmission(user_id=user.id, project_id=project.id, content="Projet validé", status="approved"))
        db.commit()

    issued = client.post("/api/certificates/issue", headers=headers, json={"learning_path_id": path["id"]})
    assert issued.status_code == 200
    uid = issued.json()["certificate_uid"]

    verified = client.get(f"/api/certificates/verify/{uid}")
    assert verified.status_code == 200
    assert verified.json()["certificate_uid"] == uid

    pdf = client.get(f"/api/certificates/{uid}/pdf")
    assert pdf.status_code == 200
    assert pdf.content.startswith(b"%PDF-1.4")
    assert pdf.content.endswith(b"%%EOF\n")
    assert b"DATA QUEST" in pdf.content
