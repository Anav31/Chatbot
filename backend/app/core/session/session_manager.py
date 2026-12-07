import secrets
import time

from threading import Lock
from contextlib import contextmanager

from fastapi import HTTPException


class SessionManager:

    def __init__(self):

        self.sessions = {}

        self.lead_collection_sessions = {}
        self.session_contexts = {}
        self.session_courses = {}
        self.completed_sessions = {}

        self.active_requests = set()

        self.lock = Lock()

        self.ttl = 1800
        self.max_sessions = 1000

    def _remove_session(self, token):

        self.sessions.pop(token, None)

        self.lead_collection_sessions.pop(token, None)
        self.session_contexts.pop(token, None)
        self.session_courses.pop(token, None)
        self.completed_sessions.pop(token, None)

        self.active_requests.discard(token)

    def _cleanup_expired_sessions(self, now):

        expired = [
            token
            for token, last_access in self.sessions.items()
            if (
                now - last_access >= self.ttl
                and token not in self.active_requests
            )
        ]

        for token in expired:
            self._remove_session(token)

    def create_session(self):

        with self.lock:

            now = time.monotonic()

            self._cleanup_expired_sessions(now)

            if len(self.sessions) >= self.max_sessions:

                raise HTTPException(
                    status_code=503,
                    detail="Session capacity reached."
                )

            token = secrets.token_urlsafe(32)

            self.sessions[token] = now

            return token

    @contextmanager
    def acquire_session(self, token: str):

        with self.lock:

            now = time.monotonic()

            self._cleanup_expired_sessions(now)

            if token not in self.sessions:

                raise HTTPException(
                    status_code=401,
                    detail="Invalid or expired session."
                )

            if token in self.active_requests:

                raise HTTPException(
                    status_code=409,
                    detail="A request is already being processed."
                )

            self.active_requests.add(token)
            self.sessions[token] = now

        try:

            yield

        finally:

            with self.lock:

                self.active_requests.discard(token)

                if token in self.sessions:
                    self.sessions[token] = time.monotonic()


session_manager = SessionManager()