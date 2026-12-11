
import secrets

from fastapi import (
    Security,
    HTTPException,
    Request,
    Response,
    status,
)

from fastapi.security import APIKeyHeader

from app.core.config.settings import settings
from app.core.security.admin_cookie_security import (
    AdminCookieSecurity,
)
from app.core.session.admin_session_manager import (
    AdminSessionManager,
)


admin_api_key_header = APIKeyHeader(
    name="X-Admin-API-Key",
    auto_error=False,
)


def require_admin(
    request: Request,
    response: Response,
    api_key: str | None = Security(admin_api_key_header),
):

    AdminCookieSecurity.prevent_caching(response)

    # ==========================================
    # 1. Programmatic API-key authentication
    # ==========================================

    supplied_keys = request.headers.getlist(
        "x-admin-api-key"
    )

    if supplied_keys:

        if (
            len(supplied_keys) != 1
            or not api_key
            or not secrets.compare_digest(
                api_key.encode("utf-8"),
                settings.ADMIN_API_KEY.encode("utf-8"),
            )
        ):

            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or missing admin API key",
                headers={
                    "WWW-Authenticate": "APIKey",
                    "Cache-Control": "no-store",
                },
            )

        return

    # ==========================================
    # 2. Browser session authentication
    # ==========================================

    token = AdminCookieSecurity.get_session_token(
        request
    )

    if not token:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing admin API key",
            headers={
                "WWW-Authenticate": "APIKey",
                "Cache-Control": "no-store",
            },
        )

    # ==========================================
    # 3. CSRF and session validation
    # ==========================================

    try:

        AdminCookieSecurity.validate_csrf(request)

        AdminSessionManager.validate_session(token)

    except HTTPException as error:

        headers = dict(error.headers or {})

        headers["Cache-Control"] = "no-store"

        raise HTTPException(
            status_code=error.status_code,
            detail=error.detail,
            headers=headers,
        ) from None
