import logging

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):

    errors = []

    for error in exc.errors():

        errors.append({
            "loc": [
                item if isinstance(item, int)
                else item if item in {
                    "body", "path", "query", "header",
                    "session_id", "message", "full_name",
                    "phone_number", "course_interest",
                    "lead_id", "status"
                }
                else "field"
                for item in error["loc"]
            ],
            "type": error["type"],
            "msg": "Invalid input."
        })

    logger.warning(
        "Request validation failed: %d error(s)",
        len(errors)
    )

    return JSONResponse(
        status_code=422,
        content={"detail": errors}
    )


class SecureExceptionMiddleware:

    def __init__(self, app):

        self.app = app

    async def __call__(self, scope, receive, send):

        if scope["type"] != "http":

            await self.app(scope, receive, send)
            return

        response_started = False

        async def secure_send(message):

            nonlocal response_started

            if message["type"] == "http.response.start":
                response_started = True

            await send(message)

        try:

            await self.app(
                scope,
                receive,
                secure_send
            )

        except Exception as error:

            logger.error(
                "Unexpected application error: %s",
                type(error).__name__
            )

            if response_started:
                raise

            response = JSONResponse(
                status_code=500,
                content={
                    "detail": "Internal server error."
                }
            )

            await response(scope, receive, send)