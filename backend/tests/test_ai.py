import asyncio
import json

import pytest
from cryptography.fernet import Fernet
from fastapi import Request
from sqlalchemy import select

from app.ai.deps import get_ai_provider
from app.ai.keys import decrypt_api_key, encrypt_api_key
from app.ai.mistral import MistralProvider
from app.ai.provider import AIResponse, AIProviderUnavailable
from app.config import settings
from app.database import SessionLocal
from app.main import app
from app.models import AIUsage, Exercise, User, UserAIKey
from tests.test_learning import auth_headers
from tests.test_admin import set_role


class FakeProvider:
    def __init__(self):
        self.calls = []

    async def chat(self, messages, *, model, max_tokens, json_mode=False):
        self.calls.append({"messages": messages, "model": model, "max_tokens": max_tokens, "json_mode": json_mode})
        if json_mode:
            content = json.dumps(
                {
                    "exercises": [
                        {
                            "kind": "single_choice",
                            "prompt": f"Question générée {index}",
                            "options": ["Bonne réponse", "Mauvaise réponse"],
                            "correct_answer": "Bonne réponse",
                            "explanation": "Explication générée.",
                        }
                        for index in range(1, 3)
                    ]
                }
            )
        else:
            content = "Explication pédagogique de QUESTY."
        return AIResponse(
            content=content,
            prompt_tokens=10,
            completion_tokens=5,
            total_tokens=15,
            model=model,
        )


@pytest.fixture
def fake_provider():
    provider = FakeProvider()
    app.dependency_overrides[get_ai_provider] = lambda: provider
    yield provider
    app.dependency_overrides.clear()


@pytest.fixture
def encryption_key(monkeypatch):
    key = Fernet.generate_key().decode("ascii")
    monkeypatch.setattr(settings, "ai_key_encryption_key", key)
    monkeypatch.setattr(settings, "mistral_api_key", None)
    return key


def lesson_for_user(client, headers):
    path = client.get("/api/learning/paths/python-fondamentaux", headers=headers).json()
    lesson_id = path["courses"][0]["modules"][0]["lessons"][0]["id"]
    return client.get(f"/api/learning/lessons/{lesson_id}", headers=headers).json()


def test_tutor_persists_conversation_and_usage(client, fake_provider):
    headers = auth_headers(client)
    lesson = lesson_for_user(client, headers)

    response = client.post(
        "/api/ai/tutor",
        headers=headers,
        json={"question": "Explique-moi les variables", "lesson_id": lesson["id"]},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["answer"] == "Explication pédagogique de QUESTY."
    assert data["conversation_id"] > 0
    assert data["usage"]["total_tokens"] == 15
    assert data["quota"]["daily_requests_used"] == 1
    assert fake_provider.calls[0]["json_mode"] is False

    with SessionLocal() as db:
        usage = db.scalar(select(AIUsage).where(AIUsage.conversation_id == data["conversation_id"]))
        assert usage is not None
        assert usage.endpoint == "tutor"


def test_hint_does_not_send_correction_to_provider(client, fake_provider):
    headers = auth_headers(client)
    lesson = lesson_for_user(client, headers)
    exercise = lesson["exercises"][0]

    response = client.post(f"/api/ai/hints/{exercise['id']}", headers=headers)
    assert response.status_code == 200
    assert response.json()["hint"] == "Explication pédagogique de QUESTY."
    user_message = fake_provider.calls[0]["messages"][-1]["content"]
    assert "Ne révèle pas la réponse" in user_message
    assert "correct_answer" not in user_message


def test_exercise_generation_uses_structured_json(client, fake_provider):
    headers = auth_headers(client)
    lesson = lesson_for_user(client, headers)
    set_role("python@example.com", "instructor")

    response = client.post(
        "/api/ai/exercises",
        headers=headers,
        json={"lesson_id": lesson["id"], "count": 2},
    )
    assert response.status_code == 200
    assert len(response.json()["exercises"]) == 2
    assert response.json()["saved"] is True
    assert len(response.json()["saved_exercise_ids"]) == 2
    assert fake_provider.calls[0]["json_mode"] is True
    updated_lesson = client.get(f"/api/learning/lessons/{lesson['id']}", headers=headers).json()
    assert len(updated_lesson["exercises"]) == len(lesson["exercises"]) + 2
    with SessionLocal() as db:
        assert db.scalar(select(Exercise).where(Exercise.id == response.json()["saved_exercise_ids"][0])) is not None


def test_exercise_generation_is_reserved_for_content_managers(client, fake_provider):
    headers = auth_headers(client)
    lesson = lesson_for_user(client, headers)
    response = client.post(
        "/api/ai/exercises",
        headers=headers,
        json={"lesson_id": lesson["id"], "count": 1},
    )
    assert response.status_code == 403


def test_generation_rbac_does_not_require_provider_key(client):
    headers = auth_headers(client)
    lesson = lesson_for_user(client, headers)
    response = client.post(
        "/api/ai/exercises",
        headers=headers,
        json={"lesson_id": lesson["id"], "count": 1},
    )
    assert response.status_code == 403


def test_ai_uses_server_key_automatically_without_exposing_it(client, monkeypatch, encryption_key):
    monkeypatch.setattr(settings, "mistral_api_key", "test-server-key")
    headers = auth_headers(client)
    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.email == "python@example.com"))
        db.add(UserAIKey(user_id=user.id, encrypted_key=encrypt_api_key("test-account-key")))
        db.commit()

    status = client.get("/api/ai/status", headers=headers)
    assert status.status_code == 200
    assert status.json()["configured"] is True
    assert status.json()["key_source"] == "server"
    assert "api_key" not in status.json()
    assert "test-server-key" not in status.text

    request = Request({"type": "http", "method": "POST", "path": "/api/ai/tutor", "headers": []})
    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.email == "python@example.com"))
        provider = get_ai_provider(request, db=db, current_user=user)
    assert isinstance(provider, MistralProvider)
    assert provider.api_key == "test-server-key"

    with_key = client.get(
        "/api/ai/status",
        headers={**headers, "X-Mistral-API-Key": "test-user-key"},
    )
    assert with_key.status_code == 200
    assert with_key.json()["configured"] is True
    assert with_key.json()["key_source"] == "request"
    assert "test-user-key" not in with_key.text
    assert "test-server-key" not in with_key.text


def test_ai_quota_is_enforced(client, fake_provider):
    headers = auth_headers(client)
    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.email == "python@example.com"))
        db.add(
            AIUsage(
                user_id=user.id,
                provider="fake",
                model="fake",
                endpoint="test",
                prompt_tokens=0,
                completion_tokens=0,
                total_tokens=settings.ai_daily_token_quota,
            )
        )
        db.commit()

    response = client.post("/api/ai/tutor", headers=headers, json={"question": "Bonjour"})
    assert response.status_code == 429


def test_ai_quota_is_isolated_per_client(client, fake_provider):
    headers = auth_headers(client)
    other_headers = register_student(client)

    first = client.post("/api/ai/tutor", headers=headers, json={"question": "Bonjour"})
    assert first.status_code == 200
    assert first.json()["quota"]["daily_requests_used"] == 1

    other_usage = client.get("/api/ai/usage", headers=other_headers)
    assert other_usage.status_code == 200
    assert other_usage.json()["daily_requests_used"] == 0
    assert other_usage.json()["daily_tokens_used"] == 0


def test_ai_status_does_not_expose_credentials(client, monkeypatch):
    monkeypatch.setattr(settings, "mistral_api_key", None)
    headers = auth_headers(client)
    response = client.get("/api/ai/status", headers=headers)
    assert response.status_code == 200
    assert response.json()["configured"] is False
    assert "api_key" not in response.json()


def test_provider_reads_personal_key_from_request_header():
    request = Request({
        "type": "http",
        "method": "POST",
        "path": "/api/ai/tutor",
        "headers": [(b"x-mistral-api-key", b"test-user-key")],
    })
    provider = get_ai_provider(request)
    assert isinstance(provider, MistralProvider)
    assert provider.api_key == "test-user-key"


def test_mistral_provider_requires_a_key():
    for api_key in (None, "replace-with-your-server-side-key"):
        provider = MistralProvider(api_key=api_key, base_url="https://api.mistral.ai/v1", default_model="test")
        with pytest.raises(AIProviderUnavailable):
            asyncio.run(provider.chat([{"role": "user", "content": "Bonjour"}], model="test", max_tokens=10))


def register_student(client):
    response = client.post(
        "/api/auth/register",
        json={"email": "student-ai@example.com", "username": "student_ai", "password": "password123"},
    )
    assert response.status_code == 201
    login = client.post(
        "/api/auth/login",
        json={"email": "student-ai@example.com", "password": "password123"},
    )
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def test_admin_encrypted_account_key_is_used_without_request_header(client, encryption_key):
    admin_headers = auth_headers(client)
    set_role("python@example.com", "administrator")
    student_headers = register_student(client)
    with SessionLocal() as db:
        student = db.scalar(select(User).where(User.email == "student-ai@example.com"))
        student_id = student.id

    response = client.put(
        f"/api/admin/users/{student_id}/ai-key",
        headers=admin_headers,
        json={"api_key": "test-account-key"},
    )
    assert response.status_code == 200
    assert response.json()["configured"] is True
    assert "test-account-key" not in response.text

    with SessionLocal() as db:
        record = db.scalar(select(UserAIKey).where(UserAIKey.user_id == student_id))
        assert record.encrypted_key != "test-account-key"
        assert decrypt_api_key(record.encrypted_key) == "test-account-key"

    status = client.get("/api/ai/status", headers=student_headers)
    assert status.status_code == 200
    assert status.json()["configured"] is True
    assert status.json()["key_source"] == "account"
    assert "test-account-key" not in status.text

    request = Request({"type": "http", "method": "POST", "path": "/api/ai/tutor", "headers": []})
    with SessionLocal() as db:
        student = db.get(User, student_id)
        provider = get_ai_provider(request, db=db, current_user=student)
    assert isinstance(provider, MistralProvider)
    assert provider.api_key == "test-account-key"

    logs = client.get("/api/admin/audit-logs", headers=admin_headers)
    assert logs.status_code == 200
    assert "test-account-key" not in logs.text
    assert any(log["action"] == "ai_key.updated" for log in logs.json())


def test_admin_ai_key_rbac_replace_delete_and_encryption_configuration(client, encryption_key, monkeypatch):
    admin_headers = auth_headers(client)
    student_headers = register_student(client)
    with SessionLocal() as db:
        student_id = db.scalar(select(User).where(User.email == "student-ai@example.com")).id

    forbidden = client.put(
        f"/api/admin/users/{student_id}/ai-key",
        headers=student_headers,
        json={"api_key": "test-account-key"},
    )
    assert forbidden.status_code == 403

    set_role("python@example.com", "super_admin")
    first = client.put(
        f"/api/admin/users/{student_id}/ai-key",
        headers=admin_headers,
        json={"api_key": "test-account-key"},
    )
    assert first.status_code == 200
    replaced = client.put(
        f"/api/admin/users/{student_id}/ai-key",
        headers=admin_headers,
        json={"api_key": "test-replacement-key"},
    )
    assert replaced.status_code == 200
    with SessionLocal() as db:
        records = db.scalars(select(UserAIKey).where(UserAIKey.user_id == student_id)).all()
        assert len(records) == 1
        assert decrypt_api_key(records[0].encrypted_key) == "test-replacement-key"

    deleted = client.delete(f"/api/admin/users/{student_id}/ai-key", headers=admin_headers)
    assert deleted.status_code == 200
    assert deleted.json()["configured"] is False
    assert client.delete(f"/api/admin/users/{student_id}/ai-key", headers=admin_headers).status_code == 404

    monkeypatch.setattr(settings, "ai_key_encryption_key", None)
    unavailable = client.put(
        f"/api/admin/users/{student_id}/ai-key",
        headers=admin_headers,
        json={"api_key": "test-account-key"},
    )
    assert unavailable.status_code == 503


def test_unavailable_account_encryption_returns_clean_ai_status_and_503(client, encryption_key, monkeypatch):
    monkeypatch.setattr(settings, "mistral_api_key", None)
    admin_headers = auth_headers(client)
    set_role("python@example.com", "administrator")
    student_headers = register_student(client)
    with SessionLocal() as db:
        student_id = db.scalar(select(User).where(User.email == "student-ai@example.com")).id
    assert client.put(
        f"/api/admin/users/{student_id}/ai-key",
        headers=admin_headers,
        json={"api_key": "test-account-key"},
    ).status_code == 200

    with SessionLocal() as db:
        record = db.scalar(select(UserAIKey).where(UserAIKey.user_id == student_id))
        record.encrypted_key = "not-a-valid-encrypted-key"
        db.commit()

    status = client.get("/api/ai/status", headers=student_headers)
    assert status.status_code == 200
    assert status.json()["configured"] is False
    assert status.json()["key_source"] == "account"
    response = client.post("/api/ai/tutor", headers=student_headers, json={"question": "Bonjour"})
    assert response.status_code == 503
