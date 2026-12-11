
import secrets
from threading import BoundedSemaphore

from fastapi import HTTPException, status

from app.core.config.settings import settings
from app.core.security.password_security import PasswordSecurity
from app.database.schemas.admin_auth_schema import (
    AdminIdentityResponse,
    AdminLoginRequest,
)


class AdminAuthService:

    _login_semaphore = BoundedSemaphore(
        settings.ADMIN_MAX_CONCURRENT_LOGINS
    )

    @classmethod
    def authenticate(
        cls,
        credentials: AdminLoginRequest,
    ) -> AdminIdentityResponse:

        if not settings.ADMIN_AUTH_ENABLED:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Administrator authentication is unavailable.",
            )

        acquired = cls._login_semaphore.acquire(
            blocking=False
        )

        if not acquired:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Authentication capacity reached. Please retry.",
                headers={"Retry-After": "1"},
            )

        try:

            username_valid = secrets.compare_digest(
                credentials.username.encode("utf-8"),
                settings.ADMIN_USERNAME.encode("utf-8"),
            )

            password_valid = PasswordSecurity.verify_password(
                credentials.password.get_secret_value(),
                settings.ADMIN_PASSWORD_HASH,
            )

            if not (username_valid and password_valid):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid username or password.",
                )

            return AdminIdentityResponse(
                username=settings.ADMIN_USERNAME
            )

        finally:
            cls._login_semaphore.release()
