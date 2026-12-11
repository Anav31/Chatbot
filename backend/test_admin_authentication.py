
import unittest

from threading import BoundedSemaphore
from unittest.mock import patch

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.core.config.settings import settings
from app.core.security.password_security import PasswordSecurity
from app.core.security.admin_auth_service import AdminAuthService
from app.core.security.request_protection import (
    RequestProtectionMiddleware,
)
from app.database.schemas.admin_auth_schema import (
    AdminLoginRequest,
    AdminIdentityResponse,
    AdminLoginResponse,
)


TEST_USERNAME = "test_admin"
TEST_PASSWORD = "TemporaryTestPassword123"


# ==========================================
# 1. Password Security Tests
# ==========================================

class TestPasswordSecurity(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.password_hash = PasswordSecurity.hash_password(
            TEST_PASSWORD
        )

    def test_argon2id_hash_generation(self):

        self.assertTrue(
            self.password_hash.startswith("$argon2id$")
        )

    def test_correct_password_verification(self):

        self.assertTrue(
            PasswordSecurity.verify_password(
                TEST_PASSWORD,
                self.password_hash,
            )
        )

    def test_incorrect_password_rejection(self):

        self.assertFalse(
            PasswordSecurity.verify_password(
                "IncorrectPassword123",
                self.password_hash,
            )
        )

    def test_invalid_hash_rejection(self):

        for invalid_hash in (
            "",
            "invalid_hash",
            "$argon2id$invalid",
            None,
        ):

            with self.subTest(invalid_hash=invalid_hash):

                self.assertFalse(
                    PasswordSecurity.verify_password(
                        TEST_PASSWORD,
                        invalid_hash,
                    )
                )

    def test_unique_password_salts(self):

        second_hash = PasswordSecurity.hash_password(
            TEST_PASSWORD
        )

        self.assertNotEqual(
            self.password_hash,
            second_hash,
        )

    def test_password_length_and_type_validation(self):

        for invalid_password in (
            "",
            "short",
            "a" * 14,
            "a" * 129,
            None,
            123456,
        ):

            with self.subTest(
                password_type=type(invalid_password).__name__
            ):

                with self.assertRaises(ValueError):

                    PasswordSecurity.hash_password(
                        invalid_password
                    )


# ==========================================
# 2. Authentication Schema Tests
# ==========================================

class TestAdminAuthenticationSchemas(unittest.TestCase):

    def test_valid_login_request(self):

        credentials = AdminLoginRequest(
            username=TEST_USERNAME,
            password=TEST_PASSWORD,
        )

        self.assertEqual(
            credentials.username,
            TEST_USERNAME,
        )

        self.assertEqual(
            credentials.password.get_secret_value(),
            TEST_PASSWORD,
        )

    def test_invalid_username_length(self):

        for username in ("", "ab", "a" * 65):

            with self.subTest(username=username):

                with self.assertRaises(ValidationError):

                    AdminLoginRequest(
                        username=username,
                        password=TEST_PASSWORD,
                    )

    def test_invalid_username_characters(self):

        for username in (
            "admin user",
            "admin@example.com",
            "admin<script>",
        ):

            with self.subTest(username=username):

                with self.assertRaises(ValidationError):

                    AdminLoginRequest(
                        username=username,
                        password=TEST_PASSWORD,
                    )

    def test_blank_password_rejection(self):

        for password in ("", " ", "   "):

            with self.subTest(password=password):

                with self.assertRaises(ValidationError):

                    AdminLoginRequest(
                        username=TEST_USERNAME,
                        password=password,
                    )

    def test_oversized_password_rejection(self):

        with self.assertRaises(ValidationError):

            AdminLoginRequest(
                username=TEST_USERNAME,
                password="a" * 129,
            )

    def test_invalid_input_types(self):

        invalid_requests = [
            {
                "username": 123,
                "password": TEST_PASSWORD,
            },
            {
                "username": TEST_USERNAME,
                "password": 123,
            },
            {
                "username": None,
                "password": TEST_PASSWORD,
            },
        ]

        for payload in invalid_requests:

            with self.subTest(payload=payload):

                with self.assertRaises(ValidationError):

                    AdminLoginRequest(**payload)

    def test_unexpected_role_rejection(self):

        with self.assertRaises(ValidationError):

            AdminLoginRequest(
                username=TEST_USERNAME,
                password=TEST_PASSWORD,
                role="superadmin",
            )

    def test_password_masking_and_safe_response(self):

        credentials = AdminLoginRequest(
            username=TEST_USERNAME,
            password=TEST_PASSWORD,
        )

        self.assertNotIn(
            TEST_PASSWORD,
            repr(credentials),
        )

        self.assertNotIn(
            TEST_PASSWORD,
            credentials.model_dump_json(),
        )

        response = AdminLoginResponse(
            admin=AdminIdentityResponse(
                username=TEST_USERNAME
            )
        )

        self.assertEqual(
            response.model_dump(),
            {
                "success": True,
                "message": "Login successful.",
                "admin": {
                    "username": TEST_USERNAME,
                    "role": "admin",
                },
            },
        )


# ==========================================
# 3. Credential Verification Tests
# ==========================================

class TestAdminCredentialVerification(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.password_hash = PasswordSecurity.hash_password(
            TEST_PASSWORD
        )

    def setUp(self):

        settings_patch = patch.multiple(
            settings,
            ADMIN_AUTH_ENABLED=True,
            ADMIN_USERNAME=TEST_USERNAME,
            ADMIN_PASSWORD_HASH=self.password_hash,
        )

        settings_patch.start()
        self.addCleanup(settings_patch.stop)

        semaphore_patch = patch.object(
            AdminAuthService,
            "_login_semaphore",
            BoundedSemaphore(1),
        )

        semaphore_patch.start()
        self.addCleanup(semaphore_patch.stop)

    def test_valid_credentials(self):

        identity = AdminAuthService.authenticate(
            AdminLoginRequest(
                username=TEST_USERNAME,
                password=TEST_PASSWORD,
            )
        )

        self.assertEqual(
            identity.username,
            TEST_USERNAME,
        )

        self.assertEqual(identity.role, "admin")

    def test_invalid_password(self):

        with self.assertRaises(HTTPException) as error:

            AdminAuthService.authenticate(
                AdminLoginRequest(
                    username=TEST_USERNAME,
                    password="IncorrectPassword123",
                )
            )

        self.assertEqual(
            error.exception.status_code,
            401,
        )

        self.assertEqual(
            error.exception.detail,
            "Invalid username or password.",
        )

    def test_invalid_username(self):

        with self.assertRaises(HTTPException) as error:

            AdminAuthService.authenticate(
                AdminLoginRequest(
                    username="wrong_admin",
                    password=TEST_PASSWORD,
                )
            )

        self.assertEqual(
            error.exception.status_code,
            401,
        )

        self.assertEqual(
            error.exception.detail,
            "Invalid username or password.",
        )

    def test_password_verification_for_invalid_username(self):

        with patch.object(
            PasswordSecurity,
            "verify_password",
            return_value=True,
        ) as verify_mock:

            with self.assertRaises(HTTPException) as error:

                AdminAuthService.authenticate(
                    AdminLoginRequest(
                        username="wrong_admin",
                        password=TEST_PASSWORD,
                    )
                )

            self.assertEqual(
                error.exception.status_code,
                401,
            )

            verify_mock.assert_called_once_with(
                TEST_PASSWORD,
                self.password_hash,
            )

    def test_disabled_authentication(self):

        with patch.object(
            settings,
            "ADMIN_AUTH_ENABLED",
            False,
        ):

            with self.assertRaises(HTTPException) as error:

                AdminAuthService.authenticate(
                    AdminLoginRequest(
                        username=TEST_USERNAME,
                        password=TEST_PASSWORD,
                    )
                )

            self.assertEqual(
                error.exception.status_code,
                503,
            )


# ==========================================
# 4. Concurrent Login Protection Tests
# ==========================================

class TestConcurrentLoginProtection(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.password_hash = PasswordSecurity.hash_password(
            TEST_PASSWORD
        )

    def setUp(self):

        settings_patch = patch.multiple(
            settings,
            ADMIN_AUTH_ENABLED=True,
            ADMIN_USERNAME=TEST_USERNAME,
            ADMIN_PASSWORD_HASH=self.password_hash,
        )

        settings_patch.start()
        self.addCleanup(settings_patch.stop)

        semaphore_patch = patch.object(
            AdminAuthService,
            "_login_semaphore",
            BoundedSemaphore(1),
        )

        semaphore_patch.start()
        self.addCleanup(semaphore_patch.stop)

        self.credentials = AdminLoginRequest(
            username=TEST_USERNAME,
            password=TEST_PASSWORD,
        )

    def test_login_capacity_rejection(self):

        semaphore = AdminAuthService._login_semaphore

        self.assertTrue(
            semaphore.acquire(blocking=False)
        )

        try:

            with patch.object(
                PasswordSecurity,
                "verify_password",
            ) as verify_mock:

                with self.assertRaises(HTTPException) as error:

                    AdminAuthService.authenticate(
                        self.credentials
                    )

                self.assertEqual(
                    error.exception.status_code,
                    429,
                )

                self.assertEqual(
                    error.exception.headers["Retry-After"],
                    "1",
                )

                verify_mock.assert_not_called()

        finally:

            semaphore.release()

    def test_capacity_recovery_after_invalid_credentials(self):

        with self.assertRaises(HTTPException):

            AdminAuthService.authenticate(
                AdminLoginRequest(
                    username=TEST_USERNAME,
                    password="IncorrectPassword123",
                )
            )

        identity = AdminAuthService.authenticate(
            self.credentials
        )

        self.assertEqual(
            identity.username,
            TEST_USERNAME,
        )

    def test_capacity_recovery_after_unexpected_exception(self):

        with patch.object(
            PasswordSecurity,
            "verify_password",
            side_effect=RuntimeError(
                "Simulated verification failure"
            ),
        ):

            with self.assertRaises(RuntimeError):

                AdminAuthService.authenticate(
                    self.credentials
                )

        identity = AdminAuthService.authenticate(
            self.credentials
        )

        self.assertEqual(
            identity.username,
            TEST_USERNAME,
        )


# ==========================================
# 5. Login Rate-Limiting Tests
# ==========================================

class TestAdminLoginRateLimiting(unittest.TestCase):

    def setUp(self):

        settings_patch = patch.multiple(
            settings,
            ADMIN_LOGIN_RATE_LIMIT=5,
            RATE_LIMIT_WINDOW=60,
            CHAT_RATE_LIMIT=15,
        )

        settings_patch.start()
        self.addCleanup(settings_patch.stop)

        self.app = FastAPI()

        @self.app.post("/admin/auth/login")
        def simulated_login():

            return {"success": True}

        @self.app.post("/admin/auth/login/")
        def simulated_login_with_slash():

            return {"success": True}

        @self.app.post("/chat")
        def simulated_chat():

            return {"success": True}

        self.app.add_middleware(
            RequestProtectionMiddleware
        )

        self.client = TestClient(self.app)
        self.addCleanup(self.client.close)

    def test_login_requests_within_limit(self):

        for _ in range(5):

            response = self.client.post(
                "/admin/auth/login"
            )

            self.assertEqual(
                response.status_code,
                200,
            )

    def test_login_rate_limit_exceeded(self):

        for _ in range(5):

            self.client.post("/admin/auth/login")

        response = self.client.post(
            "/admin/auth/login"
        )

        self.assertEqual(
            response.status_code,
            429,
        )

        self.assertIn(
            "Retry-After",
            response.headers,
        )

        self.assertGreater(
            int(response.headers["Retry-After"]),
            0,
        )

    def test_trailing_slash_rate_limit_consistency(self):

        for _ in range(5):

            self.client.post("/admin/auth/login")

        response = self.client.post(
            "/admin/auth/login/"
        )

        self.assertEqual(
            response.status_code,
            429,
        )

    def test_public_chat_rate_limit_isolation(self):

        for _ in range(5):

            self.client.post("/admin/auth/login")

        login_response = self.client.post(
            "/admin/auth/login"
        )

        chat_response = self.client.post("/chat")

        self.assertEqual(
            login_response.status_code,
            429,
        )

        self.assertEqual(
            chat_response.status_code,
            200,
        )

    def test_independent_client_rate_limits(self):

        middleware = RequestProtectionMiddleware(
            self.app
        )

        client_one = (
            "192.0.2.1",
            "/admin/auth/login",
        )

        client_two = (
            "192.0.2.2",
            "/admin/auth/login",
        )

        for _ in range(5):

            self.assertEqual(
                middleware.check_rate_limit(
                    client_one,
                    5,
                ),
                0,
            )

        self.assertGreater(
            middleware.check_rate_limit(
                client_one,
                5,
            ),
            0,
        )

        self.assertEqual(
            middleware.check_rate_limit(
                client_two,
                5,
            ),
            0,
        )

    def test_rate_limit_window_expiration(self):

        with patch(
            "app.core.security.request_protection.time.monotonic",
            return_value=100.0,
        ) as clock:

            middleware = RequestProtectionMiddleware(
                self.app
            )

            key = (
                "192.0.2.1",
                "/admin/auth/login",
            )

            for _ in range(5):

                self.assertEqual(
                    middleware.check_rate_limit(key, 5),
                    0,
                )

            self.assertGreater(
                middleware.check_rate_limit(key, 5),
                0,
            )

            clock.return_value = 161.0

            self.assertEqual(
                middleware.check_rate_limit(key, 5),
                0,
            )


if __name__ == "__main__":

    unittest.main(verbosity=2)
