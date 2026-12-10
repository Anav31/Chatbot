
import unittest

from unittest.mock import patch
from uuid import uuid4

from app.services.chat.chat_service import ChatService

from app.services.chat.response_router import (
    ResponseRoute,
    RoutingDecision
)

from app.services.llm.rag_service import RagService

from app.services.embeddings.embedding_service import (
    EmbeddingService
)


class TestContextualRetrieval(unittest.TestCase):

    def setUp(self):

        self.session_id = f"context-test-{uuid4().hex}"

        self.second_session_id = (
            f"context-test-{uuid4().hex}"
        )

        self.service = ChatService.intent_retrieval

        self.router = ChatService.response_router

        self.history_mock = self.start_patch(
            ChatService,
            "save_chat_history"
        )

        self.embedding_mock = self.start_patch(
            EmbeddingService,
            "generate_embedding",
            return_value=[0.0]
        )

        self.search_mock = self.start_patch(
            ChatService.faiss_service,
            "search",
            return_value=[]
        )

        self.rag_mock = self.start_patch(
            RagService,
            "generate_answer",
            return_value="Mock grounded RAG response."
        )

        self.addCleanup(self.clear_sessions)

    def start_patch(self, target, attribute, **kwargs):

        patcher = patch.object(
            target,
            attribute,
            **kwargs
        )

        mocked = patcher.start()

        self.addCleanup(patcher.stop)

        return mocked

    def clear_sessions(self):

        for storage in (
            ChatService.session_courses,
            ChatService.session_contexts,
            ChatService.lead_collection_sessions,
            ChatService.completed_sessions
        ):

            for session_id in (
                self.session_id,
                self.second_session_id
            ):

                storage.pop(session_id, None)

    def ask(self, question, session_id=None):

        return ChatService.process_message(
            message=question,
            session_id=session_id or self.session_id
        )

    def assert_direct_answer(
        self,
        response,
        expected_intent
    ):

        item = self.service.get_intent(
            expected_intent
        )

        self.assertIsNotNone(item)

        self.assertTrue(response["success"])

        self.assertEqual(
            response["response_type"],
            "kb_answer"
        )

        self.assertEqual(
            response["intent"],
            expected_intent
        )

        self.assertEqual(
            response["bot_response"],
            item["answer"]
        )

        self.assertEqual(
            response["retrieval_method"],
            "intent_matching"
        )

    def assert_no_inference(self):

        self.embedding_mock.assert_not_called()

        self.search_mock.assert_not_called()

        self.rag_mock.assert_not_called()

    def get_result(self, intent, distance=0.5):

        index = next(
            i
            for i, item in enumerate(
                ChatService.knowledge_base
            )
            if item["intent"] == intent
        )

        return {
            "index": index,
            "distance": distance
        }

    # TEST 1: CONTEXTUAL FACTUAL RETRIEVAL

    def test_contextual_factual_retrieval(self):

        self.assert_direct_answer(
            self.ask("What is PDDM?"),
            "pddm_overview"
        )

        self.assert_direct_answer(
            self.ask("Explain its benefits"),
            "pddm_course_benefits"
        )

        self.assert_direct_answer(
            self.ask("What is its duration?"),
            "pddm_duration"
        )

        self.assertEqual(
            ChatService.session_courses[self.session_id],
            "pddm"
        )

        self.assert_no_inference()

    # TEST 2: EXPLICIT COURSE SWITCHING

    def test_explicit_course_switching(self):

        self.ask("What is ADCA?")

        self.assert_direct_answer(
            self.ask("What are the benefits of PDDM?"),
            "pddm_course_benefits"
        )

        self.assert_direct_answer(
            self.ask("What is its duration?"),
            "pddm_duration"
        )

        self.assertEqual(
            ChatService.session_courses[self.session_id],
            "pddm"
        )

        self.assert_no_inference()

    # TEST 3: MULTI-INTENT COURSE SWITCHING

    def test_multi_intent_course_switching(self):

        self.ask("What is ADCA?")

        response = self.ask(
            "PDDM duration and benefits"
        )

        self.assertTrue(response["success"])

        self.assertEqual(
            response["response_type"],
            "kb_answer"
        )

        for intent in (
            "pddm_duration",
            "pddm_course_benefits"
        ):

            item = self.service.get_intent(intent)

            self.assertIsNotNone(item)

            self.assertIn(
                item["answer"],
                response["bot_response"]
            )

        self.assertEqual(
            ChatService.session_courses[self.session_id],
            "pddm"
        )

        self.assertNotIn(
            self.session_id,
            ChatService.session_contexts
        )

        self.assert_direct_answer(
            self.ask("Can I join after 12th?"),
            "pddm_eligibility"
        )

        self.assert_no_inference()

    # TEST 4: COMPARISON CONTEXT INVALIDATION

    def test_comparison_context_invalidation(self):

        self.ask("What is ADCA?")

        response = self.ask(
            "Compare ADCA and PDDM"
        )

        self.assertEqual(
            response["response_type"],
            "kb_answer"
        )

        self.assertNotIn(
            self.session_id,
            ChatService.session_courses
        )

        self.assertNotIn(
            self.session_id,
            ChatService.session_contexts
        )

        for question in (
            "Tell me more",
            "What is its duration?",
            "How will it help my career?"
        ):

            with self.subTest(question=question):

                response = self.ask(question)

                self.assertEqual(
                    response["response_type"],
                    "clarification"
                )

        self.assert_no_inference()

    # TEST 5: GENERAL INFORMATION PRESERVES COURSE

    def test_general_information_preserves_course(self):

        self.ask("What is ADCA?")

        self.assert_direct_answer(
            self.ask("What courses are available?"),
            "dotnet_courses"
        )

        self.assertEqual(
            ChatService.session_courses[self.session_id],
            "adca"
        )

        self.assert_direct_answer(
            self.ask("Tell me more"),
            "adca_overview"
        )

        self.assert_direct_answer(
            self.ask("What is its duration?"),
            "adca_duration"
        )

        self.assert_no_inference()

    # TEST 6: INDEPENDENT SESSION ISOLATION

    def test_independent_session_isolation(self):

        self.ask(
            "What is ADCA?",
            self.session_id
        )

        self.ask(
            "What is PDDM?",
            self.second_session_id
        )

        self.assert_direct_answer(
            self.ask(
                "What is its duration?",
                self.session_id
            ),
            "adca_duration"
        )

        self.assert_direct_answer(
            self.ask(
                "What is its duration?",
                self.second_session_id
            ),
            "pddm_duration"
        )

        self.ask(
            "Compare ADCA and PDDM",
            self.session_id
        )

        self.assertNotIn(
            self.session_id,
            ChatService.session_courses
        )

        self.assertEqual(
            ChatService.session_courses[
                self.second_session_id
            ],
            "pddm"
        )

        self.assert_no_inference()

    # TEST 7: MISSING COURSE INFORMATION

    def test_missing_course_information(self):

        self.ask("What is CCC?")

        self.assertIsNone(
            self.service.get_course_information(
                "ccc",
                "salary"
            )
        )

        response = self.ask(
            "What is its salary?"
        )

        self.assertEqual(
            response["response_type"],
            "fallback"
        )

        self.assertFalse(response["success"])

        self.assertIn(
            "CCC",
            response["bot_response"]
        )

        self.assertIn(
            "not available",
            response["bot_response"]
        )

        self.assert_no_inference()

    # TEST 8: UNRELATED QUERY PROTECTION

    def test_unrelated_query_protection(self):

        self.ask("What is ADCA?")

        self.search_mock.return_value = [
            self.get_result("adca_duration"),
            self.get_result("pddm_course_benefits")
        ]

        for question in (
            "What is the cost of an iPhone?",
            "What are the benefits of exercise?"
        ):

            with self.subTest(question=question):

                response = self.ask(question)

                self.assertEqual(
                    response["response_type"],
                    "soft_fallback"
                )

                self.assertFalse(
                    response["success"]
                )

                self.embedding_mock.assert_called_with(
                    question
                )

                self.assertEqual(
                    ChatService.session_courses[
                        self.session_id
                    ],
                    "adca"
                )

        self.assertEqual(
            self.embedding_mock.call_count,
            2
        )

        self.rag_mock.assert_not_called()

    # TEST 9: CONTROLLED CONTEXTUAL RAG

    def test_controlled_contextual_rag(self):

        self.ask("What is PDDM?")

        # Simulate untrusted previous conversation data.

        ChatService.session_contexts[
            self.session_id
        ] = {
            "last_intent": "adca_overview",
            "last_answer": "UNTRUSTED_PREVIOUS_ANSWER"
        }

        question = "How will it help my career?"

        response = self.ask(question)

        self.assertTrue(response["success"])

        self.assertEqual(
            response["response_type"],
            "rag_answer"
        )

        self.rag_mock.assert_called_once()

        arguments = self.rag_mock.call_args.kwargs

        self.assertIn(
            "Course under discussion: PDDM",
            arguments["question"]
        )

        self.assertIn(
            question,
            arguments["question"]
        )

        expected_parts = []

        for information_type in (
            "benefits",
            "job_roles",
            "job_sectors",
            "ai_roles"
        ):

            item = self.service.get_course_information(
                "pddm",
                information_type
            )

            if item:

                part = (
                    f"Intent: {item['intent']}\n"
                    f"Answer: {item['answer']}"
                )

                if part not in expected_parts:
                    expected_parts.append(part)

        self.assertTrue(expected_parts)

        self.assertEqual(
            arguments["context"],
            "\n\n".join(expected_parts)
        )

        self.assertNotIn(
            "UNTRUSTED_PREVIOUS_ANSWER",
            arguments["context"]
        )

        self.embedding_mock.assert_not_called()

        self.search_mock.assert_not_called()

    # TEST 10: CROSS-COURSE EVIDENCE FILTERING

    def test_cross_course_evidence_filtering(self):

        decision = RoutingDecision(
            route=ResponseRoute.CONTROLLED_RAG,
            reason="test_evidence_filtering",
            courses=["pddm"],
            information_types=["benefits"]
        )

        allowed_result = self.get_result(
            "pddm_course_benefits",
            distance=0.5
        )

        results = [

            # Incorrect course.
            self.get_result(
                "adca_duration",
                distance=0.1
            ),

            # Correct course, incorrect attribute.
            self.get_result(
                "pddm_duration",
                distance=0.2
            ),

            # General information outside scope.
            self.get_result(
                "dotnet_courses",
                distance=0.3
            ),

            # Correct course and attribute.
            allowed_result,

            # Correct intent, excessive distance.
            self.get_result(
                "pddm_course_benefits",
                distance=(
                    ChatService.MEDIUM_CONFIDENCE + 0.1
                )
            ),

            # Invalid indexes.
            {
                "index": -1,
                "distance": 0.1
            },

            {
                "index": len(
                    ChatService.knowledge_base
                ),
                "distance": 0.1
            }
        ]

        filtered = ChatService.filter_semantic_results(
            results,
            decision
        )

        self.assertEqual(
            filtered,
            [allowed_result]
        )

        self.assert_no_inference()

    # TEST 11: UNSUPPORTED GUARANTEES

    def test_unsupported_guarantees(self):

        self.ask("What is ADCA?")

        for question in (
            "Does it guarantee a job at Google?",
            "Does ADCA guarantee jobs at Google?"
        ):

            with self.subTest(question=question):

                response = self.ask(question)

                self.assertEqual(
                    response["response_type"],
                    "fallback"
                )

                self.assertFalse(
                    response["success"]
                )

                self.assertIn(
                    "cannot confirm",
                    response["bot_response"].lower()
                )

                self.assertNotIn(
                    self.session_id,
                    ChatService.lead_collection_sessions
                )

        self.assert_no_inference()

    # TEST 12: CONTEXTUAL SYNTHESIS WITHOUT COURSE

    def test_contextual_synthesis_without_course(self):

        response = self.ask(
            "How will it help my career?"
        )

        self.assertEqual(
            response["response_type"],
            "clarification"
        )

        self.assertNotIn(
            self.session_id,
            ChatService.session_courses
        )

        self.assert_no_inference()

    
    # TEST 13: CONTEXTUAL RAG FAILURE RECOVERY

    def test_contextual_rag_failure_recovery(self):

        self.ask("What is PDDM?")

        self.rag_mock.return_value = (
            RagService.FALLBACK_RESPONSE
        )

        response = self.ask(
            "How will it help my career?"
        )

        self.assertFalse(response["success"])

        self.assertEqual(
            response["response_type"],
            "fallback"
        )

        self.assertEqual(
            response["source"],
            "fallback_system"
        )

        self.assertEqual(
            response["bot_response"],
            RagService.FALLBACK_RESPONSE
        )

        self.assertFalse(
            response["escalation_required"]
        )

        self.assertEqual(
            ChatService.session_courses[self.session_id],
            "pddm"
        )

        self.rag_mock.assert_called_once()

        self.embedding_mock.assert_not_called()

        self.search_mock.assert_not_called()

    
    # TEST 14: SEMANTIC RAG FAILURE RECOVERY

    def test_semantic_rag_failure_recovery(self):

        decision = RoutingDecision(
            route=ResponseRoute.CONTROLLED_RAG,
            reason="test_semantic_rag_failure",
            courses=["pddm"],
            information_types=["benefits"]
        )

        self.search_mock.return_value = [
            self.get_result(
                "pddm_course_benefits",
                distance=0.5
            )
        ]

        self.rag_mock.return_value = (
            RagService.FALLBACK_RESPONSE
        )

        with patch.object(
            self.router,
            "classify",
            return_value=decision
        ):

            response = self.ask(
                "How will PDDM help my career?"
            )

        self.assertFalse(response["success"])

        self.assertEqual(
            response["response_type"],
            "fallback"
        )

        self.assertEqual(
            response["source"],
            "fallback_system"
        )

        self.assertEqual(
            response["bot_response"],
            RagService.FALLBACK_RESPONSE
        )

        self.assertFalse(
            response["escalation_required"]
        )

        self.embedding_mock.assert_called_once()

        self.search_mock.assert_called_once()

        self.rag_mock.assert_called_once()


    # TEST 15: SUCCESSFUL SEMANTIC RAG PRESERVATION

    def test_successful_semantic_rag_preservation(self):

        decision = RoutingDecision(
            route=ResponseRoute.CONTROLLED_RAG,
            reason="test_semantic_rag_success",
            courses=["pddm"],
            information_types=["benefits"]
        )

        self.search_mock.return_value = [
            self.get_result(
                "pddm_course_benefits",
                distance=0.5
            )
        ]

        expected_answer = "Mock grounded RAG response."

        self.rag_mock.return_value = expected_answer

        with patch.object(
            self.router,
            "classify",
            return_value=decision
        ):

            response = self.ask(
                "How will PDDM help my career?"
            )

        self.assertTrue(response["success"])

        self.assertEqual(
            response["response_type"],
            "rag_answer"
        )

        self.assertEqual(
            response["source"],
            "rag_system"
        )

        self.assertEqual(
            response["bot_response"],
            expected_answer
        )

        self.embedding_mock.assert_called_once()

        self.search_mock.assert_called_once()

        self.rag_mock.assert_called_once()


    # TEST 16: DETERMINISTIC RETRIEVAL DURING LLM FAILURE

    def test_direct_retrieval_during_llm_failure(self):

        self.rag_mock.return_value = (
            RagService.FALLBACK_RESPONSE
        )

        self.assert_direct_answer(
            self.ask("What is PDDM?"),
            "pddm_overview"
        )

        failed_response = self.ask(
            "How will it help my career?"
        )

        self.assertFalse(
            failed_response["success"]
        )

        self.assertEqual(
            failed_response["response_type"],
            "fallback"
        )

        # Factual queries must remain functional.

        self.assert_direct_answer(
            self.ask("What is its duration?"),
            "pddm_duration"
        )

        self.assert_direct_answer(
            self.ask("What courses are available?"),
            "dotnet_courses"
        )

        self.assert_direct_answer(
            self.ask("What is ADCA?"),
            "adca_overview"
        )

        self.assert_direct_answer(
            self.ask("What is its duration?"),
            "adca_duration"
        )

        self.rag_mock.assert_called_once()

        self.embedding_mock.assert_not_called()

        self.search_mock.assert_not_called()

    



if __name__ == "__main__":

    unittest.main(verbosity=2)
