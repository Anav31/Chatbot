
from fastapi import (
    APIRouter,
    HTTPException,
    Request,
    Response,
    status,
)

from app.core.security.admin_auth_service import (
    AdminAuthService,
)
from app.core.security.admin_cookie_security import (
    AdminCookieSecurity,
)
from app.core.session.admin_session_manager import (
    AdminSessionManager,
)
from app.database.schemas.admin_auth_schema import (
    AdminLoginRequest,
    AdminLoginResponse,
    AdminIdentityResponse,
    AdminLogoutResponse,
)


router = APIRouter(
    prefix="/admin/auth",
    tags=["Administrator Authentication"],
)


# ==========================================
# Administrator Login
# ==========================================

@router.post(
    "/login",
    response_model=AdminLoginResponse,
    status_code=status.HTTP_200_OK,
)
def login(
    credentials: AdminLoginRequest,
    request: Request,
    response: Response,
) -> AdminLoginResponse:

    AdminCookieSecurity.validate_origin(request)

    identity = AdminAuthService.authenticate(
        credentials
    )

    previous_token = (
        AdminCookieSecurity.get_session_token(request)
    )

    if previous_token:

        AdminSessionManager.revoke_session(
            previous_token
        )

    session_token = AdminSessionManager.create_session(
        identity.username
    )

    AdminCookieSecurity.set_session_cookie(
        response,
        session_token,
    )

    return AdminLoginResponse(
        admin=identity
    )


# ==========================================
# Current Administrator Identity
# ==========================================

@router.get(
    "/me",
    response_model=AdminIdentityResponse,
    status_code=status.HTTP_200_OK,
)
def get_current_admin(
    request: Request,
    response: Response,
) -> AdminIdentityResponse:

    AdminCookieSecurity.validate_csrf(request)

    token = AdminCookieSecurity.get_session_token(
        request
    )

    if not token:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired administrator session.",
            headers={"Cache-Control": "no-store"},
        )

    try:

        identity = AdminSessionManager.validate_session(
            token
        )

    except HTTPException as error:

        raise HTTPException(
            status_code=error.status_code,
            detail=error.detail,
            headers={"Cache-Control": "no-store"},
        ) from None

    AdminCookieSecurity.prevent_caching(response)

    return identity


# ==========================================
# Administrator Logout
# ==========================================

@router.post(
    "/logout",
    response_model=AdminLogoutResponse,
    status_code=status.HTTP_200_OK,
)
def logout(
    request: Request,
    response: Response,
) -> AdminLogoutResponse:

    AdminCookieSecurity.validate_origin(request)

    token = AdminCookieSecurity.get_session_token(
        request
    )

    if token:

        AdminSessionManager.revoke_session(
            token
        )

    AdminCookieSecurity.clear_session_cookie(
        response
    )

    return AdminLogoutResponse()
