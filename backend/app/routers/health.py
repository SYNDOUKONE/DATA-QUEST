import redis
from fastapi import APIRouter
from fastapi.responses import JSONResponse
from sqlalchemy import text

from app.config import settings
from app.database import SessionLocal

router = APIRouter(tags=["health"])


def database_ready() -> bool:
    try:
        with SessionLocal() as db:
            db.execute(text("SELECT 1"))
        return True
    except Exception:
        return False


def redis_ready() -> bool:
    client = redis.from_url(settings.redis_url, socket_connect_timeout=1, socket_timeout=1)
    try:
        return bool(client.ping())
    except Exception:
        return False
    finally:
        try:
            client.close()
        except Exception:
            pass


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "data-quest-api", "version": settings.api_version}


@router.get("/health/ready")
def readiness() -> JSONResponse:
    checks = {"database": database_ready()}
    if settings.redis_required:
        checks["redis"] = redis_ready()
    ready = all(checks.values())
    return JSONResponse(
        status_code=200 if ready else 503,
        content={"status": "ready" if ready else "unavailable", "checks": checks},
    )
