import pytest

from app.config import settings, validate_production_settings
from app.monitoring import reset_metrics
from app.routers import health
from tests.test_admin import set_role
from tests.test_learning import auth_headers


def test_security_headers_and_request_id(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    assert response.headers["referrer-policy"] == "strict-origin-when-cross-origin"
    assert response.headers["x-request-id"]


def test_readiness_checks_database_and_redis_when_required(client, monkeypatch):
    response = client.get("/api/health/ready")
    assert response.status_code == 200
    assert response.json()["checks"] == {"database": True}

    monkeypatch.setattr(health, "database_ready", lambda: False)
    response = client.get("/api/health/ready")
    assert response.status_code == 503
    assert response.json()["status"] == "unavailable"

    monkeypatch.setattr(health, "database_ready", lambda: True)
    monkeypatch.setattr(health.settings, "redis_required", True)
    monkeypatch.setattr(health, "redis_ready", lambda: False)
    response = client.get("/api/health/ready")
    assert response.status_code == 503
    assert response.json()["checks"] == {"database": True, "redis": False}


def test_metrics_are_admin_only_and_include_request_stats(client):
    reset_metrics()
    headers = auth_headers(client)
    assert client.get("/api/admin/metrics", headers=headers).status_code == 403

    client.get("/api/health")
    set_role("python@example.com", "administrator")
    response = client.get("/api/admin/metrics", headers=headers)

    assert response.status_code == 200
    payload = response.json()
    assert payload["scope"] == "process"
    assert payload["requests"] >= 3
    assert any(route["path"] == "/api/health" for route in payload["routes"])


def test_production_configuration_rejects_weak_secrets_and_wildcard_cors(monkeypatch):
    monkeypatch.setattr(settings, "environment", "production")
    monkeypatch.setattr(settings, "jwt_secret_key", "short")
    with pytest.raises(RuntimeError, match="JWT_SECRET_KEY"):
        validate_production_settings()

    monkeypatch.setattr(settings, "jwt_secret_key", "a" * 32)
    monkeypatch.setattr(settings, "cors_origins", "*")
    with pytest.raises(RuntimeError, match="CORS_ORIGINS"):
        validate_production_settings()
