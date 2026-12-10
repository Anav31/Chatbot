import unittest
import time

from app.services.chat.chat_service import ChatService


class TestIntentRetrieval(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.service = ChatService.intent_retrieval

    def test_factual_queries(self):

        test_cases = {

            "What courses are available?":
                "dotnet_courses",

            "Which courses do you offer?":
                "dotnet_courses",

            "List all available courses":
                "dotnet_courses",

            "Tell me about ADCA":
                "adca_overview",

            "What is PDDM?":
                "pddm_overview",

            "What is the duration of ADCA?":
                "adca_duration",

            "What are the fees of ADCA?":
                "course_fees",

            "What are the benefits of PDDM?":
                "pddm_course_benefits",

            "How can I apply for admission?":
                "admission_process",

            "Basic English fees":
                "basic_english_fees",

            "Advanced English schedule":
                "advanced_english_schedule",

            "CCC job opportunities":
                "ccc_job_opportunities",

            "DCA hiring sectors":
                "dca_hiring_sectors",

            "PDEAB eligibility":
                "pdeab_eligibility",

            "PDGD placements":
                "pdgd_placements",

            "CFA duration":
                "cfa_duration",

            "DEO benefits":
                "deo_course_benefits",

            "DFA learning topics":
                "dfa_learning_topics",

            "CDTP duration":
                "cdtp_duration",

            "CBC benefits":
                "cbc_course_benefits"
        }

        for query, expected_intent in test_cases.items():

            with self.subTest(query=query):

                start = time.perf_counter()

                result = self.service.resolve(query)

                elapsed = (
                    time.perf_counter() - start
                ) * 1000

                actual_intent = (

                    result.get("intent")

                    if result else None
                )

                print(

                    f"\nQuery: {query}"

                    f"\nIntent: {actual_intent}"

                    f"\nTime: {elapsed:.3f} ms"
                )

                self.assertEqual(

                    actual_intent,

                    expected_intent
                )

    def test_complex_queries(self):

        queries = [

            "Compare ADCA and PDDM",

            "Which course is best for becoming an AI engineer?",

            "Help me choose a course",

            "What is the difference between CCC and DCA?",

            "Recommend a course for me"
        ]

        for query in queries:

            with self.subTest(query=query):

                self.assertIsNone(
                    self.service.resolve(query)
                )

    def test_ambiguous_queries(self):

        queries = [

            "ADCA duration and fees",

            "PDDM salary and placements"
        ]

        for query in queries:

            with self.subTest(query=query):

                self.assertIsNone(
                    self.service.resolve(query)
                )

    def test_unrelated_query(self):

        self.assertIsNone(

            self.service.resolve(
                "What is the weather today?"
            )
        )

    def test_missing_intent(self):

        self.assertIsNone(

            self.service.get_intent(
                "nonexistent_course"
            )
        )

    def test_course_discovery(self):

        expected_courses = {

            "adca", "pddm", "pdeab", "pdgd",

            "dca", "deo", "dfa", "cbc",

            "ccc", "cdtp", "cfa",

            "basic_english", "advanced_english"
        }

        discovered = set(

            self.service.course_aliases.values()
        )

        self.assertTrue(

            expected_courses.issubset(discovered)
        )

    def test_normalization(self):

        result = self.service.resolve(

            "   WHAT IS PDDM???   "
        )

        self.assertIsNotNone(result)

        self.assertEqual(

            result["intent"],

            "pddm_overview"
        )

    def test_word_boundary(self):

        self.assertEqual(

            self.service.detect_courses(
                "education"
            ),

            []
        )

    def test_unsupported_course_information(self):

        self.assertIsNone(

            self.service.resolve(
                "CCC salary"
            )
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)