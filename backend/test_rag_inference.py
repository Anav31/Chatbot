import unittest
import numpy as np
import requests

from unittest.mock import patch, Mock
from threading import BoundedSemaphore

from app.core.config.settings import settings
from app.services.vector_db.faiss_service import FAISSService
from app.services.llm.ollama_service import OllamaService
from app.services.llm.rag_service import RagService


class TestFAISSRetrieval(unittest.TestCase):

    def setUp(self):
        self.service = FAISSService()

    def create_index(self):
        self.service.create_index([
            [1.0, 0.0],
            [0.0, 1.0]
        ])

    def test_valid_retrieval(self):
        self.create_index()

        results = self.service.search(
            [1.0, 0.0], top_k=1
        )

        self.assertEqual(results[0]["index"], 0)

    def test_uninitialized_index(self):
        self.assertEqual(
            self.service.search([1.0, 0.0]),
            []
        )

    def test_invalid_embeddings(self):
        with self.assertRaises(ValueError):
            self.service.create_index([])

    def test_oversized_top_k(self):
        self.create_index()

        results = self.service.search(
            [1.0, 0.0], top_k=10
        )

        self.assertEqual(len(results), 2)

        self.assertTrue(
            all(result["index"] >= 0 for result in results)
        )

    def test_invalid_top_k(self):
        self.create_index()

        self.assertEqual(
            self.service.search([1.0, 0.0], top_k=0),
            []
        )


class TestOllamaInference(unittest.TestCase):

    def setUp(self):
        semaphore_patch = patch.object(
            OllamaService,
            "inference_semaphore",
            BoundedSemaphore(1)
        )

        semaphore_patch.start()
        self.addCleanup(semaphore_patch.stop)

    def mock_response(self, data):
        response = Mock()
        response.json.return_value = data
        return response

    @patch("app.services.llm.ollama_service.requests.post")
    def test_successful_inference(self, mock_post):
        mock_post.return_value = self.mock_response({
            "response": "Test answer"
        })

        result = OllamaService.generate_response("Test")

        self.assertEqual(result, "Test answer")

    @patch("app.services.llm.ollama_service.requests.post")
    def test_inference_configuration(self, mock_post):
        mock_post.return_value = self.mock_response({
            "response": "Test answer"
        })

        OllamaService.generate_response("Test")

        arguments = mock_post.call_args.kwargs

        self.assertEqual(
            arguments["timeout"],
            (
                settings.LLM_CONNECT_TIMEOUT,
                settings.LLM_READ_TIMEOUT
            )
        )

        self.assertEqual(
            arguments["json"]["options"]["num_predict"],
            settings.LLM_MAX_TOKENS
        )

        self.assertEqual(
            arguments["json"]["options"]["num_ctx"],
            settings.LLM_CONTEXT_WINDOW
        )

    @patch("app.services.llm.ollama_service.requests.post")
    def test_timeout_handling(self, mock_post):
        mock_post.side_effect = requests.exceptions.Timeout

        self.assertEqual(
            OllamaService.generate_response("Test"),
            ""
        )

    @patch("app.services.llm.ollama_service.requests.post")
    def test_connection_failure(self, mock_post):
        mock_post.side_effect = requests.exceptions.ConnectionError

        self.assertEqual(
            OllamaService.generate_response("Test"),
            ""
        )

    @patch("app.services.llm.ollama_service.requests.post")
    def test_http_failure(self, mock_post):
        response = Mock()
        response.raise_for_status.side_effect = (
            requests.exceptions.HTTPError()
        )

        mock_post.return_value = response

        self.assertEqual(
            OllamaService.generate_response("Test"),
            ""
        )

    @patch("app.services.llm.ollama_service.requests.post")
    def test_invalid_response(self, mock_post):
        mock_post.return_value = self.mock_response({
            "response": None
        })

        self.assertEqual(
            OllamaService.generate_response("Test"),
            ""
        )

    @patch("app.services.llm.ollama_service.requests.post")
    def test_concurrency_limit(self, mock_post):
        semaphore = OllamaService.inference_semaphore

        semaphore.acquire()

        try:
            self.assertEqual(
                OllamaService.generate_response("Test"),
                ""
            )

            mock_post.assert_not_called()

        finally:
            semaphore.release()

    @patch("app.services.llm.ollama_service.requests.post")
    def test_capacity_release_after_failure(self, mock_post):
        mock_post.side_effect = requests.exceptions.Timeout

        OllamaService.generate_response("Test")

        mock_post.side_effect = None

        mock_post.return_value = self.mock_response({
            "response": "Recovered"
        })

        self.assertEqual(
            OllamaService.generate_response("Test"),
            "Recovered"
        )


class TestRAGService(unittest.TestCase):

    @patch.object(OllamaService, "generate_response")
    def test_insufficient_context(self, mock_generate):
        result = RagService.generate_answer(
            "Test question",
            "Short context"
        )

        self.assertIn("unable to confidently answer", result)

        mock_generate.assert_not_called()

    @patch.object(OllamaService, "generate_response")
    def test_inference_fallback(self, mock_generate):
        mock_generate.return_value = ""

        result = RagService.generate_answer(
            "Test question",
            "Relevant information. " * 20
        )

        self.assertIn("unable to confidently answer", result)

    @patch.object(OllamaService, "generate_response")
    def test_context_limit(self, mock_generate):
        mock_generate.return_value = "Test answer"

        context = "X" * settings.RAG_MAX_CONTEXT_CHARS
        context += "EXCESS_CONTEXT_MARKER"

        RagService.generate_answer(
            "Test question",
            context
        )

        prompt = mock_generate.call_args.args[0]

        self.assertNotIn("EXCESS_CONTEXT_MARKER", prompt)

        self.assertIn(
            "X" * settings.RAG_MAX_CONTEXT_CHARS,
            prompt
        )

    @patch.object(OllamaService, "generate_response")
    def test_response_limit(self, mock_generate):
        mock_generate.return_value = "A" * 2000

        result = RagService.generate_answer(
            "Test question",
            "Relevant information. " * 20
        )

        self.assertEqual(len(result), 1000)


if __name__ == "__main__":
    unittest.main(verbosity=2)