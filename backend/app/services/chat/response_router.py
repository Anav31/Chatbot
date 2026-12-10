
import re
from enum import Enum
from dataclasses import dataclass, field
from typing import Optional

from app.services.retrieval.intent_retrieval_service import (
    IntentRetrievalService
)


class ResponseRoute(str, Enum):

    DIRECT_KB = "direct_kb"
    CLARIFICATION = "clarification"
    CAREER_GUIDANCE = "career_guidance"
    KB_COMPARISON = "kb_comparison"
    MULTI_INTENT_KB = "multi_intent_kb"
    SEMANTIC_RETRIEVAL = "semantic_retrieval"
    CONTROLLED_RAG = "controlled_rag"
    ESCALATION = "escalation"
    FALLBACK = "fallback"


@dataclass
class RoutingDecision:

    route: ResponseRoute
    reason: str

    courses: list[str] = field(default_factory=list)

    information_types: list[str] = field(
        default_factory=list
    )

    matched_item: Optional[dict] = None

    context_items: list[dict] = field(
        default_factory=list
    )

    response: Optional[str] = None


class ResponseRouter:

    COMPARISON_PATTERNS = (
        r"\bcompare\b",
        r"\bcomparison\b",
        r"\bdifference\b",
        r"\bversus\b",
        r"\bvs\b"
    )

    GUIDANCE_PATTERNS = (
        r"\bhelp me choose\b",
        r"\bchoose a career path\b",
        r"\bcareer guidance\b",
        r"\bwhich course should i\b",
        r"\bwhich course is best\b",
        r"\bwhich course is suitable\b",
        r"\bbest course for\b",
        r"\brecommend (?:me )?(?:a |the )?course\b",
        r"\bwhich is better\b",
        r"\bwhat should i study\b",
        r"\bwhat should i learn\b"
    )

    ESCALATION_PATTERNS = (
        r"(?:please )?(?:call|contact) me",
        r"(?:can|could) (?:you|someone) call me",
        r"i (?:want|need|would like) to "
        r"(?:speak|talk) (?:to|with) "
        r"(?:a |an |your )?(?:counsell?or|someone)",

        r"(?:please )?connect me "
        r"(?:to|with) (?:a |your )?counsell?or",

        r"i (?:want|need) (?:a )?counsell?or",

        r"i (?:want|need|would like) "
        r"(?:admission|counselling|counseling)",

        r"i (?:want|would like) to "
        r"(?:join|enroll|enrol|take admission)"
        r"(?: in .+)?",

        r"(?:can|could) i "
        r"(?:speak|talk) (?:to|with) "
        r"(?:a |your )?counsell?or"
    )

    SYNTHESIS_PATTERNS = (
        r"\bhow will\b",
        r"\bhow does\b",
        r"\bwhy should\b",
        r"\bhow can\b",
        r"\bexplain how\b",
        r"\bexplain why\b",
        r"\bwhat makes\b"
    )

    CONTEXTUAL_OVERVIEW_PATTERNS = (
        r"tell me more",
        r"tell me more about it",
        r"tell me more about this course",
        r"more details",
        r"more information",
        r"explain more",
        r"elaborate"
    )

    CONTEXTUAL_SYNTHESIS_PATTERNS = (
        r"how (?:will|can|does) "
        r"(?:it|this course|the course) "
        r"help (?:me|my career|me in my career)",

        r"how (?:will|can|does) "
        r"(?:it|this course|the course) "
        r"help me get a job",

        r"why should i choose "
        r"(?:it|this course|the course)",

        r"how (?:will|can|does) "
        r"(?:it|this course|the course) "
        r"improve my career prospects"
    )

    UNSUPPORTED_CLAIM_PATTERNS = (
        r"\bguarantee(?:s|d)?\b",
        r"\bguaranteed employment\b",
        r"\b100 percent placement\b",
        r"\b100 percent job\b",
        r"\bassured job\b",
        r"\bassured placement\b",
        r"\bdefinitely get a job\b"
    )

    CAREER_SYNTHESIS_TYPES = (
        "benefits",
        "job_roles",
        "job_sectors",
        "ai_roles"
    )

    COURSE_SPECIFIC_TYPES = {
        "duration",
        "eligibility",
        "benefits",
        "salary",
        "ai_roles",
        "job_roles",
        "job_sectors",
        "learning_topics",
        "modules",
        "semester_structure"
    }

    def __init__(
        self,
        intent_retrieval: IntentRetrievalService
    ):

        self.intent_retrieval = intent_retrieval

    @staticmethod
    def _matches_patterns(text, patterns):

        return any(
            re.search(pattern, text)
            for pattern in patterns
        )

    def is_explicit_escalation(self, message):

        normalized = self.intent_retrieval.normalize(
            message
        )

        return any(
            re.fullmatch(pattern, normalized)
            for pattern in self.ESCALATION_PATTERNS
        )

    def is_comparison_query(self, message):

        normalized = self.intent_retrieval.normalize(
            message
        )

        return self._matches_patterns(
            normalized,
            self.COMPARISON_PATTERNS
        )

    def is_guidance_query(self, message):

        normalized = self.intent_retrieval.normalize(
            message
        )

        return self._matches_patterns(
            normalized,
            self.GUIDANCE_PATTERNS
        )

    def requires_synthesis(self, message):

        normalized = self.intent_retrieval.normalize(
            message
        )

        return self._matches_patterns(
            normalized,
            self.SYNTHESIS_PATTERNS
        )

    @staticmethod
    def generate_course_clarification(
        information_types
    ):

        if "eligibility" in information_types:

            return (
                "Eligibility requirements may vary "
                "depending on the course.\n\n"
                "Which course are you interested in?"
            )

        if "duration" in information_types:

            return (
                "Which course would you like to know "
                "the duration of?"
            )

        return (
            "Could you please specify which course "
            "you are interested in so I can provide "
            "the relevant information?"
        )

    @staticmethod
    def generate_guidance_response():

        return (
            "I can help you explore suitable courses "
            "based on your educational background "
            "and career interests.\n\n"
            "Please tell me:\n"
            "1. Your highest qualification.\n"
            "2. Your area of interest.\n"
            "3. Your career goal."
        )

    def resolve_contextual_query(
        self,
        active_course,
        information_types
    ) -> RoutingDecision:

        # No active course, or invalid course context.

        if (
            not active_course
            or not self.intent_retrieval.get_course_overview(
                active_course
            )
        ):

            return RoutingDecision(
                route=ResponseRoute.CLARIFICATION,
                reason="contextual_course_missing",
                information_types=information_types,
                response=self.generate_course_clarification(
                    information_types
                )
            )

        # Multiple factual attributes for the active course.

        if len(information_types) > 1:

            return RoutingDecision(
                route=ResponseRoute.MULTI_INTENT_KB,
                reason="contextual_multi_intent_match",
                courses=[active_course],
                information_types=information_types
            )

        # Strict course-specific knowledge base retrieval.

        information_type = information_types[0]

        matched_item = (
            self.intent_retrieval.get_course_information(
                course=active_course,
                information_type=information_type
            )
        )

        if matched_item:

            return RoutingDecision(
                route=ResponseRoute.DIRECT_KB,
                reason="contextual_intent_match",
                courses=[active_course],
                information_types=information_types,
                matched_item=matched_item
            )

        # Never substitute another course's information.

        course_name = (
            active_course
            .replace("_", " ")
            .upper()
        )

        information_name = (
            information_type
            .replace("_", " ")
        )

        return RoutingDecision(
            route=ResponseRoute.FALLBACK,
            reason="contextual_information_unavailable",
            courses=[active_course],
            information_types=information_types,
            response=(
                f"Specific information about "
                f"{information_name} for {course_name} "
                f"is not available in our current "
                f"knowledge base.\n\n"
                f"You may contact an admission counselor "
                f"for accurate and updated information."
            )
        )

    def resolve_contextual_synthesis(
        self,
        message,
        active_course
    ) -> Optional[RoutingDecision]:

        normalized = self.intent_retrieval.normalize(
            message
        )

        is_overview = any(
            re.fullmatch(pattern, normalized)
            for pattern in self.CONTEXTUAL_OVERVIEW_PATTERNS
        )

        is_synthesis = any(
            re.fullmatch(pattern, normalized)
            for pattern in self.CONTEXTUAL_SYNTHESIS_PATTERNS
        )

        if not is_overview and not is_synthesis:
            return None

        # A contextual reference requires a valid course.

        if (
            not active_course
            or not self.intent_retrieval.get_course_overview(
                active_course
            )
        ):

            return RoutingDecision(
                route=ResponseRoute.CLARIFICATION,
                reason="contextual_course_missing",
                response=self.generate_course_clarification([])
            )

        # Simple requests for more information do not
        # require LLM inference.

        if is_overview:

            return self.resolve_contextual_query(
                active_course=active_course,
                information_types=["overview"]
            )

        # Retrieve verified course-specific KB entries
        # instead of previous conversation answers.

        context_items = []

        for information_type in self.CAREER_SYNTHESIS_TYPES:

            item = (
                self.intent_retrieval.get_course_information(
                    course=active_course,
                    information_type=information_type
                )
            )

            if item:

                context_items.append(item)

        if not context_items:

            return RoutingDecision(
                route=ResponseRoute.FALLBACK,
                reason="contextual_synthesis_evidence_missing",
                courses=[active_course],
                response=(
                    "I do not have sufficient information "
                    "about the career benefits of this "
                    "course in our current knowledge base.\n\n"
                    "Please contact an admission counselor "
                    "for further guidance."
                )
            )

        return RoutingDecision(
            route=ResponseRoute.CONTROLLED_RAG,
            reason="contextual_synthesis_requested",
            courses=[active_course],
            information_types=list(
                self.CAREER_SYNTHESIS_TYPES
            ),
            context_items=context_items
        )

    def classify(
        self,
        message: str,
        active_course: Optional[str] = None
    ) -> RoutingDecision:

        normalized = self.intent_retrieval.normalize(
            message
        )

        if not normalized:

            return RoutingDecision(
                route=ResponseRoute.FALLBACK,
                reason="empty_query",
                response="Please enter a valid question."
            )

        courses = (
            self.intent_retrieval.detect_courses(message)
        )

        information_types = (
            self.intent_retrieval.detect_information_types(
                message
            )
        )

        # 1. Explicit counselor or admission request

        if self.is_explicit_escalation(message):

            return RoutingDecision(
                route=ResponseRoute.ESCALATION,
                reason="explicit_escalation",
                courses=courses,
                information_types=information_types
            )

        # 1.1 Unsupported guarantees and assurances

        if self._matches_patterns(
            normalized,
            self.UNSUPPORTED_CLAIM_PATTERNS
        ):

            return RoutingDecision(
                route=ResponseRoute.FALLBACK,
                reason="unsupported_guarantee_request",
                courses=courses,
                information_types=information_types,
                response=(
                    "I cannot confirm a guaranteed job, "
                    "placement, salary or other outcome "
                    "from the available information.\n\n"
                    "Please contact an admission counselor "
                    "to confirm the institute's official "
                    "policies and commitments."
                )
            )

        # 2. Course comparison

        if self.is_comparison_query(message):

            if len(courses) < 2:

                return RoutingDecision(
                    route=ResponseRoute.CLARIFICATION,
                    reason="comparison_courses_missing",
                    courses=courses,
                    response=(
                        "Which two courses would you "
                        "like me to compare?"
                    )
                )

            return RoutingDecision(
                route=ResponseRoute.KB_COMPARISON,
                reason="explicit_course_comparison",
                courses=courses,
                information_types=information_types
            )

        # 3. Personalized course or career guidance

        if self.is_guidance_query(message):

            return RoutingDecision(
                route=ResponseRoute.CAREER_GUIDANCE,
                reason="personalized_guidance",
                courses=courses,
                information_types=information_types,
                response=self.generate_guidance_response()
            )

        # 3.1 Ambiguous multi-course references

        if len(courses) > 1 and not information_types:

            course_names = " and ".join(
                course.replace("_", " ").upper()
                for course in courses
            )

            return RoutingDecision(
                route=ResponseRoute.CLARIFICATION,
                reason="ambiguous_course_reference",
                courses=courses,
                information_types=information_types,
                response=(
                    f"You mentioned {course_names}.\n\n"
                    "Which course would you like to know "
                    "more about, or would you like me "
                    "to compare them?"
                )
            )

        # 4. Direct factual retrieval

        matched_item = self.intent_retrieval.resolve(
            message
        )

        if courses and matched_item:

            return RoutingDecision(
                route=ResponseRoute.DIRECT_KB,
                reason="direct_intent_match",
                courses=courses,
                information_types=information_types,
                matched_item=matched_item
            )

        # 4.1 Deterministic contextual factual retrieval

        if not courses:

            contextual_types = (
                self.intent_retrieval
                .detect_contextual_information_types(
                    message
                )
            )

            # Preserve explicitly general institute queries.

            explicit_general_query = any(
                re.fullmatch(pattern, normalized)
                for intent, patterns in (
                    self.intent_retrieval
                    .GENERAL_PATTERNS.items()
                )
                for pattern in patterns
            )

            if (
                contextual_types
                and not explicit_general_query
            ):

                return self.resolve_contextual_query(
                    active_course=active_course,
                    information_types=contextual_types
                )

            # Prevent an implicit exact match from selecting
            # an unrelated course without explicit context.

            if matched_item:

                matched_course = (
                    self.intent_retrieval
                    .get_course_from_intent(
                        matched_item.get("intent", "")
                    )
                )

                if matched_course:

                    if not active_course:

                        return RoutingDecision(
                            route=ResponseRoute.CLARIFICATION,
                            reason="implicit_course_match",
                            information_types=information_types,
                            response=(
                                self.generate_course_clarification(
                                    information_types
                                )
                            )
                        )

                    if matched_course != active_course:

                        return RoutingDecision(
                            route=ResponseRoute.CLARIFICATION,
                            reason="contextual_course_mismatch",
                            information_types=information_types,
                            response=(
                                self.generate_course_clarification(
                                    information_types
                                )
                            )
                        )

                return RoutingDecision(
                    route=ResponseRoute.DIRECT_KB,
                    reason="direct_intent_match",
                    courses=courses,
                    information_types=information_types,
                    matched_item=matched_item
                )
            
        # 5. Multiple factual requirements

        if courses and (
            len(information_types) > 1
            or len(courses) > 1
        ):

            return RoutingDecision(
                route=ResponseRoute.MULTI_INTENT_KB,
                reason="multiple_factual_requirements",
                courses=courses,
                information_types=information_types
            )

        # 6. Missing course information

        if (
            not courses
            and not active_course
            and self.COURSE_SPECIFIC_TYPES.intersection(
                information_types
            )
        ):

            return RoutingDecision(
                route=ResponseRoute.CLARIFICATION,
                reason="course_not_specified",
                information_types=information_types,
                response=self.generate_course_clarification(
                    information_types
                )
            )

        # 7. Controlled contextual synthesis

        if not courses:

            contextual_decision = (
                self.resolve_contextual_synthesis(
                    message=message,
                    active_course=active_course
                )
            )

            if contextual_decision is not None:
                return contextual_decision

        # 7.1 Explicit course-related synthesis

        if self.requires_synthesis(message):

            if len(courses) == 1:

                return RoutingDecision(
                    route=ResponseRoute.CONTROLLED_RAG,
                    reason="synthesis_requested",
                    courses=courses,
                    information_types=information_types
                )

            return RoutingDecision(
                route=ResponseRoute.CLARIFICATION,
                reason="synthesis_scope_unclear",
                response=(
                    "Could you please specify the "
                    "DOT-NET Institute course or "
                    "admission topic you would like "
                    "me to explain?"
                )
            )

        # 8. Semantic retrieval for remaining queries

        return RoutingDecision(
            route=ResponseRoute.SEMANTIC_RETRIEVAL,
            reason="semantic_search_required",
            courses=courses,
            information_types=information_types
        )
