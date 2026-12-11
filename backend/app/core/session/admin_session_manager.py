
import hashlib
import re
import secrets
import time

from dataclasses import dataclass
from threading import Lock

from fastapi import HTTPException, status

from app.core.config.settings import settings
from app.database.schemas.admin_auth_schema import (
    AdminIdentityResponse,
)


@dataclass
class AdminSession:

    username: str
    created_at: float
    last_activity: float


class AdminSessionManager:

    _sessions: dict[str, AdminSession] = {}

    _lock = Lock()

    _token_pattern = re.compile(
        r"[A-Za-z0-9_-]{43}"
    )

    @staticmethod
    def _hash_token(token: str) -> str:

        return hashlib.sha256(
            token.encode("utf-8")
        ).hexdigest()

    @classmethod
    def _is_valid_token(cls, token: str) -> bool:

        return (
            isinstance(token, str)
            and cls._token_pattern.fullmatch(token)
            is not None
        )

    @staticmethod
    def _is_expired(
        session: AdminSession,
        now: float,
    ) -> bool:

        idle_expired = (
            now - session.last_activity
            >= settings.ADMIN_SESSION_IDLE_TIMEOUT
        )

        absolute_expired = (
            now - session.created_at
            >= settings.ADMIN_SESSION_MAX_AGE
        )

        return idle_expired or absolute_expired

    @classmethod
    def _cleanup_expired_sessions(
        cls,
        now: float,
    ) -> None:

        # Caller must hold the session lock.

        expired_keys = [
            token_hash
            for token_hash, session in cls._sessions.items()
            if cls._is_expired(session, now)
        ]

        for token_hash in expired_keys:

            del cls._sessions[token_hash]

    @classmethod
    def create_session(cls, username: str) -> str:

        if not settings.ADMIN_AUTH_ENABLED:

            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Administrator authentication is unavailable.",
            )

        if username != settings.ADMIN_USERNAME:

            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid administrator identity.",
            )

        with cls._lock:

            now = time.monotonic()

            cls._cleanup_expired_sessions(now)

            if len(cls._sessions) >= settings.ADMIN_MAX_SESSIONS:

                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail="Administrator session capacity reached.",
                )

            while True:

                token = secrets.token_urlsafe(32)

                token_hash = cls._hash_token(token)

                if token_hash not in cls._sessions:
                    break

            cls._sessions[token_hash] = AdminSession(
                username=username,
                created_at=now,
                last_activity=now,
            )

            return token

    @classmethod
    def validate_session(
        cls,
        token: str,
    ) -> AdminIdentityResponse:

        if (
            not settings.ADMIN_AUTH_ENABLED
            or not cls._is_valid_token(token)
        ):

            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired administrator session.",
            )

        token_hash = cls._hash_token(token)

        with cls._lock:

            now = time.monotonic()

            cls._cleanup_expired_sessions(now)

            session = cls._sessions.get(token_hash)

            if session is None:

                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid or expired administrator session.",
                )

            if session.username != settings.ADMIN_USERNAME:

                del cls._sessions[token_hash]

                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid or expired administrator session.",
                )

            session.last_activity = now

            return AdminIdentityResponse(
                username=session.username
            )

    @classmethod
    def revoke_session(cls, token: str) -> bool:

        if not cls._is_valid_token(token):
            return False

        token_hash = cls._hash_token(token)

        with cls._lock:

            return (
                cls._sessions.pop(token_hash, None)
                is not None
            )

    @classmethod
    def revoke_all_sessions(cls) -> None:

        with cls._lock:

            cls._sessions.clear()
