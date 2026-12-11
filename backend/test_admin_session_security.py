
import hashlib
import unittest

from unittest.mock import patch

from fastapi import (
    FastAPI,
    Depends,
    HTTPException,
)

from fastapi.testclient import TestClient
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware

from app.core.config.settings import settings

from app.core.security.password_security import (
    PasswordSecurity,
)

from app.core.security.admin_auth import (
    require_admin,
)

from app.core.security.admin_cookie_security import (
    AdminCookieSecurity,
)

from app.core.security.request_protection import (
    RequestProtectionMiddleware,
)

from app.core.security.admin_response_security import (
    AdminResponseSecurityMiddleware,
)

from app.core.security.exception_handlers import (
    validation_exception_handler,
    SecureExceptionMiddleware,
)

from app.core.session.admin_session_manager import (
    AdminSessionManager,
)

from app.api.routes.admin_auth_routes import (
    router as admin_auth_router,
)


TEST_USERNAME = "test_admin"
TEST_PASSWORD = "TemporaryTestPassword123"
TEST_API_KEY = "temporary-test-api-key-" + "a" * 32

TRUSTED_ORIGIN = "http://localhost:5173"
PUBLIC_ORIGIN = "http://public.example"
UNTRUSTED_ORIGIN = "https://untrusted.example"

COOKIE_NAME = AdminCookieSecurity.COOKIE_NAME

LOGIN_PATH = "/admin/auth/login"
IDENTITY_PATH = "/admin/auth/me"
LOGOUT_PATH = "/admin/auth/logout"


# ==========================================
# Shared Test Configuration
# ==========================================

class AdminSecurityTestBase(unittest.TestCase):

    def setUp(self):

        settings_patch = patch.multiple(
            settings,
            APP_ENV="development",
            ADMIN_AUTH_ENABLED=True,
            ADMIN_USERNAME=TEST_USERNAME,
            ADMIN_API_KEY=TEST_API_KEY,
            ADMIN_SESSION_IDLE_TIMEOUT=1800,
            ADMIN_SESSION_MAX_AGE=28800,
            ADMIN_MAX_SESSIONS=20,
            ADMIN_LOGIN_RATE_LIMIT=5,
            RATE_LIMIT_WINDOW=60,
            ALLOWED_ORIGINS=[
                TRUSTED_ORIGIN,
                PUBLIC_ORIGIN,
            ],
            ADMIN_ALLOWED_ORIGINS=[
                TRUSTED_ORIGIN,
            ],
        )

        settings_patch.start()
        self.addCleanup(settings_patch.stop)

        AdminSessionManager.revoke_all_sessions()

        self.addCleanup(
            AdminSessionManager.revoke_all_sessions
        )


# ==========================================
# 1. Session Manager Security
# ==========================================

class TestAdminSessionManager(AdminSecurityTestBase):

    def test_unique_tokens_and_hashed_storage(self):

        first = AdminSessionManager.create_session(
            TEST_USERNAME
        )

        second = AdminSessionManager.create_session(
            TEST_USERNAME
        )

        self.assertEqual(len(first), 43)
        self.assertEqual(len(second), 43)

        self.assertNotEqual(first, second)

        self.assertNotIn(
            first,
            AdminSessionManager._sessions,
        )

        token_hash = hashlib.sha256(
            first.encode("utf-8")
        ).hexdigest()

        self.assertIn(
            token_hash,
            AdminSessionManager._sessions,
        )

    def test_invalid_and_unknown_tokens(self):

        for token in (
            None,
            "",
            "invalid",
            "a" * 43,
            "a" * 44,
        ):

            with self.subTest(token=token):

                with self.assertRaises(
                    HTTPException
                ) as error:

                    AdminSessionManager.validate_session(
                        token
                    )

                self.assertEqual(
                    error.exception.status_code,
                    401,
                )

    def test_idle_expiration_boundary(self):

        with patch(
            "app.core.session.admin_session_manager.time.monotonic",
            return_value=100.0,
        ) as clock:

            token = AdminSessionManager.create_session(
                TEST_USERNAME
            )

            clock.return_value = 1900.0

            with self.assertRaises(
                HTTPException
            ) as error:

                AdminSessionManager.validate_session(
                    token
                )

            self.assertEqual(
                error.exception.status_code,
                401,
            )

    def test_activity_refreshes_idle_timeout(self):

        with patch(
            "app.core.session.admin_session_manager.time.monotonic",
            return_value=100.0,
        ) as clock:

            token = AdminSessionManager.create_session(
                TEST_USERNAME
            )

            clock.return_value = 1800.0

            AdminSessionManager.validate_session(
                token
            )

            clock.return_value = 3500.0

            identity = (
                AdminSessionManager.validate_session(
                    token
                )
            )

            self.assertEqual(
                identity.username,
                TEST_USERNAME,
            )

    def test_absolute_expiration_despite_activity(self):

        with patch(
            "app.core.session.admin_session_manager.time.monotonic",
            return_value=100.0,
        ) as clock:

            token = AdminSessionManager.create_session(
                TEST_USERNAME
            )

            for elapsed in range(
                900,
                28800,
                900,
            ):

                clock.return_value = 100.0 + elapsed

                AdminSessionManager.validate_session(
                    token
                )

            clock.return_value = 28900.0

            with self.assertRaises(
                HTTPException
            ) as error:

                AdminSessionManager.validate_session(
                    token
                )

            self.assertEqual(
                error.exception.status_code,
                401,
            )

    def test_session_capacity_and_recovery(self):

        with patch.object(
            settings,
            "ADMIN_MAX_SESSIONS",
            2,
        ):

            first = AdminSessionManager.create_session(
                TEST_USERNAME
            )

            AdminSessionManager.create_session(
                TEST_USERNAME
            )

            with self.assertRaises(
                HTTPException
            ) as error:

                AdminSessionManager.create_session(
                    TEST_USERNAME
                )

            self.assertEqual(
                error.exception.status_code,
                503,
            )

            AdminSessionManager.revoke_session(
                first
            )

            replacement = (
                AdminSessionManager.create_session(
                    TEST_USERNAME
                )
            )

            self.assertEqual(
                len(replacement),
                43,
            )

    def test_expired_sessions_release_capacity(self):

        with patch.object(
            settings,
            "ADMIN_MAX_SESSIONS",
            1,
        ):

            with patch(
                "app.core.session.admin_session_manager.time.monotonic",
                return_value=100.0,
            ) as clock:

                AdminSessionManager.create_session(
                    TEST_USERNAME
                )

                clock.return_value = 1900.0

                token = (
                    AdminSessionManager.create_session(
                        TEST_USERNAME
                    )
                )

                self.assertEqual(len(token), 43)

                self.assertEqual(
                    len(AdminSessionManager._sessions),
                    1,
                )

    def test_revoked_session_rejected(self):

        token = AdminSessionManager.create_session(
            TEST_USERNAME
        )

        self.assertTrue(
            AdminSessionManager.revoke_session(token)
        )

        with self.assertRaises(
            HTTPException
        ) as error:

            AdminSessionManager.validate_session(
                token
            )

        self.assertEqual(
            error.exception.status_code,
            401,
        )

    def test_global_session_revocation(self):

        tokens = [
            AdminSessionManager.create_session(
                TEST_USERNAME
            )
            for _ in range(3)
        ]

        AdminSessionManager.revoke_all_sessions()

        self.assertEqual(
            len(AdminSessionManager._sessions),
            0,
        )

        for token in tokens:

            with self.assertRaises(HTTPException):

                AdminSessionManager.validate_session(
                    token
                )

    def test_disabled_authentication_rejects_sessions(self):

        token = AdminSessionManager.create_session(
            TEST_USERNAME
        )

        with patch.object(
            settings,
            "ADMIN_AUTH_ENABLED",
            False,
        ):

            with self.assertRaises(
                HTTPException
            ) as validation_error:

                AdminSessionManager.validate_session(
                    token
                )

            self.assertEqual(
                validation_error.exception.status_code,
                401,
            )

            with self.assertRaises(
                HTTPException
            ) as creation_error:

                AdminSessionManager.create_session(
                    TEST_USERNAME
                )

            self.assertEqual(
                creation_error.exception.status_code,
                503,
            )


# ==========================================
# 2. HTTP Authentication and Security
# ==========================================

class TestAdminAuthenticationEndpoints(
    AdminSecurityTestBase
):

    @classmethod
    def setUpClass(cls):

        cls.password_hash = (
            PasswordSecurity.hash_password(
                TEST_PASSWORD
            )
        )

    def setUp(self):

        super().setUp()

        password_patch = patch.object(
            settings,
            "ADMIN_PASSWORD_HASH",
            self.password_hash,
        )

        password_patch.start()

        self.addCleanup(password_patch.stop)

        self.app = FastAPI()

        self.app.add_exception_handler(
            RequestValidationError,
            validation_exception_handler,
        )

        self.app.add_middleware(
            RequestProtectionMiddleware
        )

        self.app.add_middleware(
            SecureExceptionMiddleware
        )

        self.app.add_middleware(
            AdminResponseSecurityMiddleware
        )

        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=settings.ALLOWED_ORIGINS,
            allow_credentials=True,
            allow_methods=["GET", "POST", "PUT"],
            allow_headers=[
                "Content-Type",
                "X-Admin-API-Key",
            ],
        )

        self.app.include_router(
            admin_auth_router
        )

        @self.app.get(
            "/analytics/test",
            dependencies=[Depends(require_admin)],
        )
        def protected_read():

            return {"authorized": True}

        @self.app.put(
            "/leads/test",
            dependencies=[Depends(require_admin)],
        )
        def protected_write():

            return {"updated": True}

        self.client = TestClient(
            self.app,
            base_url="http://localhost:8000",
        )

        self.addCleanup(self.client.close)

    def login(
        self,
        origin=TRUSTED_ORIGIN,
        password=TEST_PASSWORD,
    ):

        headers = {}

        if origin is not None:

            headers["Origin"] = origin

        return self.client.post(
            LOGIN_PATH,
            json={
                "username": TEST_USERNAME,
                "password": password,
            },
            headers=headers,
        )

    def test_successful_login_and_cookie_attributes(self):

        response = self.login()

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.json()["admin"]["username"],
            TEST_USERNAME,
        )

        cookie = response.headers[
            "set-cookie"
        ].lower()

        self.assertIn("httponly", cookie)
        self.assertIn("samesite=strict", cookie)
        self.assertIn("max-age=28800", cookie)
        self.assertIn("path=/", cookie)

        self.assertNotIn("domain=", cookie)
        self.assertNotIn("; secure", cookie)

        token = self.client.cookies.get(
            COOKIE_NAME
        )

        self.assertIsNotNone(token)

        self.assertNotIn(token, response.text)

        self.assertNotIn(
            TEST_PASSWORD,
            response.text,
        )

        self.assertEqual(
            response.headers["cache-control"],
            "no-store",
        )

    def test_production_secure_cookie(self):

        with patch.object(
            settings,
            "APP_ENV",
            "production",
        ):

            response = self.login()

            self.assertEqual(
                response.status_code,
                200,
            )

            self.assertIn(
                "; secure",
                response.headers["set-cookie"].lower(),
            )

    def test_invalid_credentials(self):

        response = self.login(
            password="IncorrectPassword123"
        )

        self.assertEqual(response.status_code, 401)

        self.assertNotIn(
            "set-cookie",
            response.headers,
        )

        self.assertEqual(
            response.headers["cache-control"],
            "no-store",
        )

    def test_login_rejects_untrusted_origins(self):

        for origin in (
            UNTRUSTED_ORIGIN,
            PUBLIC_ORIGIN,
            None,
            "null",
        ):

            with self.subTest(origin=origin):

                response = self.login(
                    origin=origin
                )

                self.assertEqual(
                    response.status_code,
                    403,
                )

    def test_identity_requires_authentication(self):

        response = self.client.get(
            IDENTITY_PATH
        )

        self.assertEqual(
            response.status_code,
            401,
        )

    def test_authenticated_identity(self):

        self.assertEqual(
            self.login().status_code,
            200,
        )

        response = self.client.get(
            IDENTITY_PATH,
            headers={
                "Origin": TRUSTED_ORIGIN,
            },
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.json(),
            {
                "username": TEST_USERNAME,
                "role": "admin",
            },
        )

    def test_login_rotates_existing_session(self):

        self.assertEqual(
            self.login().status_code,
            200,
        )

        old_token = self.client.cookies.get(
            COOKIE_NAME
        )

        self.assertEqual(
            self.login().status_code,
            200,
        )

        new_token = self.client.cookies.get(
            COOKIE_NAME
        )

        self.assertNotEqual(
            old_token,
            new_token,
        )

        with self.assertRaises(HTTPException):

            AdminSessionManager.validate_session(
                old_token
            )

    def test_logout_revokes_session_and_clears_cookie(self):

        self.assertEqual(
            self.login().status_code,
            200,
        )

        token = self.client.cookies.get(
            COOKIE_NAME
        )

        response = self.client.post(
            LOGOUT_PATH,
            headers={
                "Origin": TRUSTED_ORIGIN,
            },
        )

        self.assertEqual(response.status_code, 200)

        self.assertIn(
            "max-age=0",
            response.headers["set-cookie"].lower(),
        )

        self.assertIsNone(
            self.client.cookies.get(COOKIE_NAME)
        )

        with self.assertRaises(HTTPException):

            AdminSessionManager.validate_session(
                token
            )

        self.assertEqual(
            self.client.get(
                IDENTITY_PATH
            ).status_code,
            401,
        )

    def test_logout_rejects_untrusted_origin(self):

        self.assertEqual(
            self.login().status_code,
            200,
        )

        response = self.client.post(
            LOGOUT_PATH,
            headers={
                "Origin": UNTRUSTED_ORIGIN,
            },
        )

        self.assertEqual(response.status_code, 403)

        self.assertEqual(
            self.client.get(
                IDENTITY_PATH
            ).status_code,
            200,
        )

    def test_cookie_authorizes_protected_read(self):

        self.assertEqual(
            self.login().status_code,
            200,
        )

        response = self.client.get(
            "/analytics/test",
            headers={
                "Origin": TRUSTED_ORIGIN,
            },
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.headers["cache-control"],
            "no-store",
        )

    def test_cookie_authorizes_trusted_write(self):

        self.assertEqual(
            self.login().status_code,
            200,
        )

        response = self.client.put(
            "/leads/test",
            headers={
                "Origin": TRUSTED_ORIGIN,
            },
        )

        self.assertEqual(
            response.status_code,
            200,
        )

    def test_cookie_rejects_untrusted_write(self):

        self.assertEqual(
            self.login().status_code,
            200,
        )

        for origin in (
            UNTRUSTED_ORIGIN,
            PUBLIC_ORIGIN,
            None,
        ):

            headers = {}

            if origin is not None:

                headers["Origin"] = origin

            response = self.client.put(
                "/leads/test",
                headers=headers,
            )

            self.assertEqual(
                response.status_code,
                403,
            )

    def test_public_origin_cannot_read_admin_data(self):

        self.assertEqual(
            self.login().status_code,
            200,
        )

        for path in (
            IDENTITY_PATH,
            "/analytics/test",
        ):

            response = self.client.get(
                path,
                headers={
                    "Origin": PUBLIC_ORIGIN,
                },
            )

            self.assertEqual(
                response.status_code,
                403,
            )

    def test_api_key_compatibility(self):

        response = self.client.put(
            "/leads/test",
            headers={
                "X-Admin-API-Key": TEST_API_KEY,
            },
        )

        self.assertEqual(
            response.status_code,
            200,
        )

    def test_invalid_api_key_does_not_fallback(self):

        self.assertEqual(
            self.login().status_code,
            200,
        )

        response = self.client.get(
            "/analytics/test",
            headers={
                "X-Admin-API-Key": "invalid-key",
            },
        )

        self.assertEqual(
            response.status_code,
            401,
        )

    def test_validation_errors_do_not_expose_password(self):

        sensitive_password = (
            "SensitiveTestPassword123" * 10
        )

        response = self.client.post(
            LOGIN_PATH,
            headers={
                "Origin": TRUSTED_ORIGIN,
            },
            json={
                "username": TEST_USERNAME,
                "password": sensitive_password,
            },
        )

        self.assertEqual(
            response.status_code,
            422,
        )

        self.assertNotIn(
            sensitive_password,
            response.text,
        )

        self.assertEqual(
            response.headers["cache-control"],
            "no-store",
        )

    def test_credentialed_cors(self):

        response = self.client.options(
            LOGIN_PATH,
            headers={
                "Origin": TRUSTED_ORIGIN,
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": (
                    "content-type"
                ),
            },
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.headers[
                "access-control-allow-origin"
            ],
            TRUSTED_ORIGIN,
        )

        self.assertEqual(
            response.headers[
                "access-control-allow-credentials"
            ],
            "true",
        )

    def test_untrusted_cors_origin_rejected(self):

        response = self.client.options(
            LOGIN_PATH,
            headers={
                "Origin": UNTRUSTED_ORIGIN,
                "Access-Control-Request-Method": "POST",
            },
        )

        self.assertEqual(
            response.status_code,
            400,
        )

        self.assertNotIn(
            "access-control-allow-origin",
            response.headers,
        )

    def test_login_rate_limit_and_cache_protection(self):

        for _ in range(5):

            response = self.login(
                password="IncorrectPassword123"
            )

            self.assertEqual(
                response.status_code,
                401,
            )

        response = self.login()

        self.assertEqual(
            response.status_code,
            429,
        )

        self.assertIn(
            "retry-after",
            response.headers,
        )

        self.assertEqual(
            response.headers["cache-control"],
            "no-store",
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)
