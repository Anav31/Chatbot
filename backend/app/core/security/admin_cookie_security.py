
from fastapi import HTTPException, Request, Response, status

from app.core.config.settings import settings


class AdminCookieSecurity:

    COOKIE_NAME = "admin_session"

    SAFE_METHODS = frozenset({
        "GET",
        "HEAD",
        "OPTIONS",
    })

    @staticmethod
    def requires_secure_cookie() -> bool:

        return settings.APP_ENV in {
            "staging",
            "production",
        }

    @classmethod
    def set_session_cookie(
        cls,
        response: Response,
        token: str,
    ) -> None:

        response.set_cookie(
            key=cls.COOKIE_NAME,
            value=token,
            max_age=settings.ADMIN_SESSION_MAX_AGE,
            path="/",
            secure=cls.requires_secure_cookie(),
            httponly=True,
            samesite="strict",
        )

        cls.prevent_caching(response)

    @classmethod
    def clear_session_cookie(
        cls,
        response: Response,
    ) -> None:

        response.delete_cookie(
            key=cls.COOKIE_NAME,
            path="/",
            secure=cls.requires_secure_cookie(),
            httponly=True,
            samesite="strict",
        )

        cls.prevent_caching(response)

    @classmethod
    def get_session_token(
        cls,
        request: Request,
    ) -> str | None:

        return request.cookies.get(
            cls.COOKIE_NAME
        )

    @staticmethod
    def prevent_caching(
        response: Response,
    ) -> None:

        response.headers["Cache-Control"] = "no-store"
        response.headers["Pragma"] = "no-cache"

    @staticmethod
    def validate_origin(
        request: Request,
    ) -> None:

        origins = request.headers.getlist("origin")

        if (
            len(origins) != 1
            or origins[0] not in settings.ADMIN_ALLOWED_ORIGINS
        ):

            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Request origin is not permitted.",
            )

    @classmethod
    def validate_csrf(
        cls,
        request: Request,
    ) -> None:

        if (
            request.method.upper() in cls.SAFE_METHODS
            and not request.headers.getlist("origin")
        ):
            return

        cls.validate_origin(request)
