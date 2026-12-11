import math
import time

from collections import deque
from threading import Lock

from starlette.responses import JSONResponse

from app.core.config.settings import settings


class RequestProtectionMiddleware:

    MAX_TRACKED_CLIENTS = 10000

    def __init__(self, app):

        self.app = app
        self.requests = {}
        self.lock = Lock()
        self.last_cleanup = time.monotonic()

    def check_rate_limit(self, key, limit):

        now = time.monotonic()
        window = settings.RATE_LIMIT_WINDOW
        cutoff = now - window

        with self.lock:

            if now - self.last_cleanup >= window:

                expired = [
                    k for k, timestamps in self.requests.items()
                    if not timestamps or timestamps[-1] <= cutoff
                ]

                for k in expired:
                    del self.requests[k]

                self.last_cleanup = now

            if key not in self.requests:

                if len(self.requests) >= self.MAX_TRACKED_CLIENTS:
                    return window

                self.requests[key] = deque()

            timestamps = self.requests[key]

            while timestamps and timestamps[0] <= cutoff:
                timestamps.popleft()

            if len(timestamps) >= limit:

                return max(
                    1,
                    math.ceil(timestamps[0] + window - now)
                )

            timestamps.append(now)

            return 0

    async def __call__(self, scope, receive, send):

        if scope["type"] != "http":

            await self.app(scope, receive, send)
            return

        method = scope["method"]
        path = scope["path"].rstrip("/")

        if method == "POST":

            limits = {
                "/chat": settings.CHAT_RATE_LIMIT,
                "/chat/session": settings.LEAD_RATE_LIMIT,
                "/leads": settings.LEAD_RATE_LIMIT,
                "/admin/auth/login": settings.ADMIN_LOGIN_RATE_LIMIT
            }

            if path in limits:

                client = scope.get("client")
                client_ip = client[0] if client else "unknown"

                retry_after = self.check_rate_limit(
                    (client_ip, path),
                    limits[path]
                )

                if retry_after:

                    response = JSONResponse(
                        status_code=429,
                        content={
                            "detail": "Too many requests. Please try again later."
                        },
                        headers={
                            "Retry-After": str(retry_after)
                        }
                    )

                    await response(scope, receive, send)
                    return

        if method in {"POST", "PUT", "PATCH"}:

            headers = dict(scope.get("headers", []))
            content_length = headers.get(b"content-length")

            if content_length is not None:

                try:

                    declared_size = int(content_length)

                    if declared_size < 0:
                        raise ValueError

                except ValueError:

                    response = JSONResponse(
                        status_code=400,
                        content={
                            "detail": "Invalid Content-Length."
                        }
                    )

                    await response(scope, receive, send)
                    return

                if declared_size > settings.MAX_REQUEST_SIZE:

                    response = JSONResponse(
                        status_code=413,
                        content={
                            "detail": "Request body too large."
                        }
                    )

                    await response(scope, receive, send)
                    return

            body = bytearray()

            while True:

                message = await receive()

                if message["type"] == "http.disconnect":
                    return

                chunk = message.get("body", b"")

                if len(body) + len(chunk) > settings.MAX_REQUEST_SIZE:

                    response = JSONResponse(
                        status_code=413,
                        content={
                            "detail": "Request body too large."
                        }
                    )

                    await response(scope, receive, send)
                    return

                body.extend(chunk)

                if not message.get("more_body", False):
                    break

            body_delivered = False

            async def replay_receive():

                nonlocal body_delivered

                if not body_delivered:

                    body_delivered = True

                    return {
                        "type": "http.request",
                        "body": bytes(body),
                        "more_body": False
                    }

                return await receive()

            await self.app(scope, replay_receive, send)

        else:

            await self.app(scope, receive, send)