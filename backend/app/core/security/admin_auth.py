import secrets

from fastapi import Security, HTTPException, status
from fastapi.security import APIKeyHeader

from app.core.config.settings import settings


admin_api_key_header = APIKeyHeader(
    name="X-Admin-API-Key",
    auto_error=False
)


def require_admin(
    api_key: str = Security(admin_api_key_header)
):
    if not api_key or not secrets.compare_digest(
        api_key.encode("utf-8"),
        settings.ADMIN_API_KEY.encode("utf-8")
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing admin API key",
            headers={"WWW-Authenticate": "APIKey"}
        )