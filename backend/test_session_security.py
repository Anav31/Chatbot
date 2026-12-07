import unittest

from fastapi import HTTPException
from app.core.session.session_manager import SessionManager

class TestSessionSecurity(unittest.TestCase):

    def setUp(self):
        self.manager = SessionManager()

    def test_token_generation(self):
        first = self.manager.create_session()
        second = self.manager.create_session()

        self.assertEqual(len(first), 43)
        self.assertNotEqual(first, second)

    def test_valid_session(self):
        token = self.manager.create_session()

        with self.manager.acquire_session(token):
            self.assertIn(
                token, self.manager.active_requests
            )

        self.assertNotIn(
            token, self.manager.active_requests
        )

    def test_invalid_session(self):
        with self.assertRaises(HTTPException) as error:
            with self.manager.acquire_session("invalid"):
                pass

        self.assertEqual(error.exception.status_code, 401)

    def test_session_expiration_and_cleanup(self):
        token = self.manager.create_session()

        stores = [
            self.manager.session_contexts,
            self.manager.session_courses,
            self.manager.lead_collection_sessions,
            self.manager.completed_sessions
        ]

        for store in stores:
            store[token] = {"test": True}

        self.manager.sessions[token] -= 1801

        with self.assertRaises(HTTPException) as error:
            with self.manager.acquire_session(token):
                pass

        self.assertEqual(error.exception.status_code, 401)
        self.assertNotIn(token, self.manager.sessions)

        for store in stores:
            self.assertNotIn(token, store)

    def test_session_isolation(self):
        first = self.manager.create_session()
        second = self.manager.create_session()

        self.manager.session_contexts[first] = {
            "course": "Python"
        }

        self.manager.session_contexts[second] = {
            "course": "Java"
        }

        self.assertEqual(
            self.manager.session_contexts[first]["course"],
            "Python"
        )

        self.assertEqual(
            self.manager.session_contexts[second]["course"],
            "Java"
        )

    def test_overlapping_request(self):
        token = self.manager.create_session()

        with self.manager.acquire_session(token):

            with self.assertRaises(HTTPException) as error:
                with self.manager.acquire_session(token):
                    pass

            self.assertEqual(
                error.exception.status_code, 409
            )

    def test_independent_sessions(self):
        first = self.manager.create_session()
        second = self.manager.create_session()

        with self.manager.acquire_session(first):
            with self.manager.acquire_session(second):

                self.assertEqual(
                    len(self.manager.active_requests), 2
                )

    def test_active_session_protection(self):
        token = self.manager.create_session()

        with self.manager.acquire_session(token):

            self.manager.sessions[token] -= 1801
            self.manager.create_session()

            self.assertIn(token, self.manager.sessions)

    def test_exception_releases_session(self):
        token = self.manager.create_session()

        with self.assertRaises(ValueError):
            with self.manager.acquire_session(token):
                raise ValueError("Test exception")

        self.assertNotIn(
            token, self.manager.active_requests
        )

        with self.manager.acquire_session(token):
            pass

    def test_session_capacity(self):
        self.manager.max_sessions = 2

        self.manager.create_session()
        self.manager.create_session()

        with self.assertRaises(HTTPException) as error:
            self.manager.create_session()

        self.assertEqual(error.exception.status_code, 503)


if __name__ == "__main__":
    unittest.main(verbosity=2)