
import unittest
import time

from unittest.mock import patch

from app.services.chat.chat_service import ChatService

from app.services.chat.response_router import ResponseRoute

from app.services.llm.rag_service import RagService

from app.services.embeddings.embedding_service import (
    EmbeddingService
)


class TestResponseRouting(unittest.TestCase):

    def setUp(self):

        self.session_id = "response-routing-test-session"

        self.router = ChatService.response_router

        self.history_patch = patch.object(
            ChatService,
            "save_chat_history"
        )

        self.history_patch.start()

        self.addCleanup(self.history_patch.stop)
        self.addCleanup(self.clear_session)

        self.clear_session()

    def clear_session(self):

        for storage in (
            ChatService.session_contexts,
            ChatService.session_courses,
            ChatService.lead_collection_sessions,
            ChatService.completed_sessions
        ):

            storage.pop(self.session_id, None)

    def verify_route(self, question, expected_route):

        decision = self.router.classify(question)

        self.assertEqual(
            decision.route,
            expected_route,
            msg=f"Incorrect route for: {question}"
        )

    def verify_response(
        self,
        question,
        expected_response_type
    ):

        with patch.object(
            RagService,
            "generate_answer"
        ) as rag_mock, patch.object(
            EmbeddingService,
            "generate_embedding"
        ) as embedding_mock:

            start = time.perf_counter()

            response = ChatService.process_message(
                message=question,
                session_id=self.session_id
            )

            elapsed = time.perf_counter() - start

            self.assertEqual(
                response["response_type"],
                expected_response_type
            )

            self.assertTrue(response["success"])

            self.assertTrue(
                response["bot_response"].strip()
            )

            rag_mock.assert_not_called()

            embedding_mock.assert_not_called()

            print(
                f"\nQuestion: {question}"
                f"\nResponse type: "
                f"{response['response_type']}"
                f"\nExecution time: {elapsed:.4f}s"
            )

            return response

    # TEST 1: GENERAL COURSE INFORMATION

    def test_available_courses(self):

        question = "What courses are available?"

        self.verify_route(
            question,
            ResponseRoute.DIRECT_KB
        )

        self.verify_response(
            question,
            "kb_answer"
        )

    # TEST 2: COURSE OVERVIEW

    def test_course_overview(self):

        question = "What is ADCA?"

        self.verify_route(
            question,
            ResponseRoute.DIRECT_KB
        )

        response = self.verify_response(
            question,
            "kb_answer"
        )

        self.assertEqual(
            response["intent"],
            "adca_overview"
        )

    # TEST 3: COURSE BENEFITS

    def test_course_benefits(self):

        question = "What are the benefits of PDDM?"

        self.verify_route(
            question,
            ResponseRoute.DIRECT_KB
        )

        response = self.verify_response(
            question,
            "kb_answer"
        )

        self.assertEqual(
            response["intent"],
            "pddm_course_benefits"
        )

    # TEST 4: ADMISSION INFORMATION

    def test_admission_process(self):

        question = "How can I apply for admission?"

        self.verify_route(
            question,
            ResponseRoute.DIRECT_KB
        )

        self.verify_response(
            question,
            "kb_answer"
        )

    # TEST 5: AMBIGUOUS ELIGIBILITY

    def test_eligibility_clarification(self):

        question = "Can I join after 12th?"

        self.verify_route(
            question,
            ResponseRoute.CLARIFICATION
        )

        self.verify_response(
            question,
            "clarification"
        )

    # TEST 6: CAREER GUIDANCE

    def test_career_guidance(self):

        question = "Help me choose a career path."

        self.verify_route(
            question,
            ResponseRoute.CAREER_GUIDANCE
        )

        self.verify_response(
            question,
            "career_guidance"
        )

        self.assertNotIn(
            self.session_id,
            ChatService.lead_collection_sessions
        )

    # TEST 7: COURSE COMPARISON

    def test_course_comparison(self):

        question = "Compare ADCA and PDDM."

        self.verify_route(
            question,
            ResponseRoute.KB_COMPARISON
        )

        response = self.verify_response(
            question,
            "kb_answer"
        )

        for intent in (
            "adca_overview",
            "pddm_overview"
        ):

            item = ChatService.intent_retrieval.get_intent(
                intent
            )

            self.assertIn(
                item["answer"],
                response["bot_response"]
            )

    # TEST 8: MULTIPLE INFORMATION TYPES

    def test_multi_intent_query(self):

        question = "PDDM duration and benefits"

        self.verify_route(
            question,
            ResponseRoute.MULTI_INTENT_KB
        )

        response = self.verify_response(
            question,
            "kb_answer"
        )

        for intent in (
            "pddm_duration",
            "pddm_course_benefits"
        ):

            item = ChatService.intent_retrieval.get_intent(
                intent
            )

            self.assertIn(
                item["answer"],
                response["bot_response"]
            )

    # TEST 9: INCOMPLETE COMPARISON

    def test_incomplete_comparison(self):

        question = "Compare ADCA"

        self.verify_route(
            question,
            ResponseRoute.CLARIFICATION
        )

        self.verify_response(
            question,
            "clarification"
        )

    # TEST 10: EXPLICIT ESCALATION

    def test_counselor_escalation(self):

        question = "I want to speak to a counselor."

        self.verify_route(
            question,
            ResponseRoute.ESCALATION
        )

        self.verify_response(
            question,
            "lead_collection"
        )

        self.assertEqual(
            ChatService.lead_collection_sessions[
                self.session_id
            ]["state"],
            "awaiting_name"
        )

    # TEST 11: INFORMATIONAL CONTACT QUERY

    def test_contact_information(self):

        decision = self.router.classify(
            "What is the counselor's phone number?"
        )

        self.assertNotEqual(
            decision.route,
            ResponseRoute.ESCALATION
        )

    # TEST 12: NO RELEVANT SEMANTIC RESULTS

    def test_semantic_fallback(self):

        with patch.object(
            EmbeddingService,
            "generate_embedding",
            return_value=[0.0]
        ), patch.object(
            ChatService.faiss_service,
            "search",
            return_value=[]
        ), patch.object(
            RagService,
            "generate_answer"
        ) as rag_mock:

            response = ChatService.process_message(
                message="Who is the president of America?",
                session_id=self.session_id
            )

            self.assertEqual(
                response["response_type"],
                "soft_fallback"
            )

            self.assertFalse(response["success"])

            rag_mock.assert_not_called()

    # TEST 13: MEDIUM CONFIDENCE BYPASSES RAG

    def test_medium_confidence_clarification(self):

        index = next(
            i for i, item in enumerate(
                ChatService.knowledge_base
            )
            if item["intent"] == "dotnet_courses"
        )

        distance = (
            ChatService.HIGH_CONFIDENCE
            + ChatService.MEDIUM_CONFIDENCE
        ) / 2

        with patch.object(
            EmbeddingService,
            "generate_embedding",
            return_value=[0.0]
        ), patch.object(
            ChatService.faiss_service,
            "search",
            return_value=[
                {
                    "index": index,
                    "distance": distance
                }
            ]
        ), patch.object(
            RagService,
            "generate_answer"
        ) as rag_mock:

            response = ChatService.process_message(
                message="Tell me something interesting",
                session_id=self.session_id
            )

            self.assertEqual(
                response["response_type"],
                "clarification"
            )

            rag_mock.assert_not_called()


if __name__ == "__main__":

    unittest.main(verbosity=2)
