import re
import time
from datetime import datetime, timezone
from threading import Lock

from starlette.types import ASGIApp, Message, Receive, Scope, Send

_lock = Lock()
_started_at = datetime.now(timezone.utc)
_requests = 0
_errors = 0
_client_errors = 0
_total_duration_ms = 0.0
_routes: dict[tuple[str, str], dict[str, float | int]] = {}


def reset_metrics() -> None:
    global _started_at, _requests, _errors, _client_errors, _total_duration_ms, _routes
    with _lock:
        _started_at = datetime.now(timezone.utc)
        _requests = 0
        _errors = 0
        _client_errors = 0
        _total_duration_ms = 0.0
        _routes = {}


def _record_request(method: str, path: str, status_code: int, duration_ms: float) -> None:
    global _requests, _errors, _client_errors, _total_duration_ms
    with _lock:
        _requests += 1
        _errors += int(status_code >= 500)
        _client_errors += int(400 <= status_code < 500)
        _total_duration_ms += duration_ms
        key = (method, path)
        route = _routes.setdefault(key, {"requests": 0, "errors": 0, "total_duration_ms": 0.0})
        route["requests"] = int(route["requests"]) + 1
        route["errors"] = int(route["errors"]) + int(status_code >= 500)
        route["total_duration_ms"] = float(route["total_duration_ms"]) + duration_ms


def metrics_snapshot() -> dict:
    with _lock:
        routes = [
            {
                "method": method,
                "path": path,
                "requests": int(values["requests"]),
                "errors": int(values["errors"]),
                "avg_duration_ms": round(float(values["total_duration_ms"]) / int(values["requests"]), 2),
            }
            for (method, path), values in _routes.items()
        ]
        requests = _requests
        errors = _errors
        client_errors = _client_errors
        total_duration_ms = _total_duration_ms
        started_at = _started_at
    routes.sort(key=lambda route: (route["path"], route["method"]))
    return {
        "scope": "process",
        "started_at": started_at.isoformat(),
        "requests": requests,
        "errors": errors,
        "client_errors": client_errors,
        "error_rate": round((errors / requests) * 100, 2) if requests else 0,
        "avg_duration_ms": round(total_duration_ms / requests, 2) if requests else 0,
        "routes": routes,
    }


def _metric_path(scope: Scope) -> str:
    path = scope.get("path", "")
    path = re.sub(r"/[0-9a-fA-F-]{8,}(?=/|$)", "/{id}", path)
    return re.sub(r"/\d+(?=/|$)", "/{id}", path)


class RequestMetricsMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        started = time.perf_counter()
        status_code = 500

        async def send_with_status(message: Message) -> None:
            nonlocal status_code
            if message["type"] == "http.response.start":
                status_code = message["status"]
            await send(message)

        try:
            await self.app(scope, receive, send_with_status)
        finally:
            _record_request(
                scope.get("method", "GET"),
                _metric_path(scope),
                status_code,
                (time.perf_counter() - started) * 1000,
            )
