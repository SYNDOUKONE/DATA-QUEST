import asyncio
import json

import pytest
from fastapi import Request
from sqlalchemy import select

from app.ai.deps import get_ai_provider
from app.ai.mistral import MistralProvider
from app.ai.provider import AIResponse, AIProviderUnavailable
from app.config import settings
from app.database import SessionLocal
from app.main import app
from app.models import AIUsage, Exercise, User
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


def test_ai_uses_request_key_without_server_fallback(client, monkeypatch):
    monkeypatch.setattr(settings, "mistral_api_key", "test-server-key")
    headers = auth_headers(client)
    response = client.post("/api/ai/tutor", headers=headers, json={"question": "Bonjour"})
    assert response.status_code == 503

    status = client.get("/api/ai/status", headers=headers)
    assert status.status_code == 200
    assert status.json()["configured"] is False
    assert status.json()["key_source"] == "request"
    assert "api_key" not in status.json()

    with_key = client.get(
        "/api/ai/status",
        headers={**headers, "X-Mistral-API-Key": "test-user-key"},
    )
    assert with_key.status_code == 200
    assert with_key.json()["configured"] is True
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
