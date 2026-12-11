
from starlette.datastructures import MutableHeaders


class AdminResponseSecurityMiddleware:

    def __init__(self, app):

        self.app = app

    async def __call__(self, scope, receive, send):

        if scope["type"] != "http":

            await self.app(scope, receive, send)
            return

        path = scope.get("path", "").rstrip("/")

        method = scope.get("method", "").upper()

        is_admin_response = (
            path == "/admin"
            or path.startswith("/admin/")
            or path == "/analytics"
            or path.startswith("/analytics/")
            or (
                (
                    path == "/leads"
                    or path.startswith("/leads/")
                )
                and method != "POST"
            )
        )

        if not is_admin_response:

            await self.app(scope, receive, send)
            return

        async def secure_send(message):

            if message["type"] == "http.response.start":

                headers = MutableHeaders(scope=message)

                headers["Cache-Control"] = "no-store"

                headers["Pragma"] = "no-cache"

            await send(message)

        await self.app(scope, receive, secure_send)
