import uuid

from starlette.datastructures import MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send


class SecurityHeadersMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request_id = uuid.uuid4().hex

        async def send_with_headers(message: Message) -> None:
            if message["type"] == "http.response.start":
                headers = MutableHeaders(scope=message)
                values = {
                    "X-Content-Type-Options": "nosniff",
                    "X-Frame-Options": "DENY",
                    "Referrer-Policy": "strict-origin-when-cross-origin",
                    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
                    "Cross-Origin-Opener-Policy": "same-origin",
                    "X-Request-ID": request_id,
                }
                if scope.get("scheme") == "https":
                    values["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
                for key, value in values.items():
                    if key.lower() not in headers:
                        headers.append(key, value)
            await send(message)

        await self.app(scope, receive, send_with_headers)
