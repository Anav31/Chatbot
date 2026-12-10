import re
from collections import defaultdict


class IntentRetrievalService:

    EXCLUDED_INTENTS = {
        "high_priority_lead",
        "lead_completed",
        "unknown_query",
        "connect_counselor"
    }

    INFORMATION_TYPES = {

        "duration": (
            "duration", "how long", "course length",
            "how many months", "how many years"
        ),

        "eligibility": (
            "eligibility", "eligible", "qualification",
            "prerequisites", "can i join",
            "who can join", "requirements"
        ),

        "fees": (
            "fee", "fees", "cost", "price",
            "installment", "installments"
        ),

        "benefits": (
            "benefit", "benefits", "advantages"
        ),

        "placements": (
            "placement", "placements",
            "placement assistance"
        ),

        "internship": (
            "internship", "internships"
        ),

        "salary": (
            "salary", "salaries", "earning",
            "salary package"
        ),

        "ai_roles": (
            "ai roles", "ai job roles"
        ),

        "job_roles": (
            "jobs", "job roles", "job opportunities",
            "career opportunities", "career options"
        ),

        "job_sectors": (
            "job sectors", "hiring sectors",
            "industries", "employment sectors"
        ),

        "learning_mode": (
            "learning mode", "online", "offline",
            "classroom", "hybrid"
        ),

        "learning_topics": (
            "syllabus", "curriculum", "topics",
            "subjects", "what will i learn",
            "what do i learn"
        ),

        "modules": (
            "module", "modules"
        ),

        "semester_structure": (
            "semester", "semesters",
            "semester structure"
        ),

        "schedule": (
            "schedule", "timing", "timings",
            "class timings"
        ),

        "certification": (
            "certificate", "certification"
        )
    }

    SUFFIX_MAPPING = {

        "benefits": (
            "course_benefits", "benefits"
        ),

        "job_roles": (
            "job_roles", "job_opportunities"
        ),

        "job_sectors": (
            "job_sectors", "hiring_sectors"
        )
    }

    GENERAL_PATTERNS = {

        "dotnet_courses": (
            r"what courses are available",
            r"which courses do you offer",
            r"what courses do you offer",
            r"what courses are offered",
            r"list (?:all )?(?:available )?courses",
            r"show (?:me )?(?:all )?(?:available )?courses",
            r"available courses",
            r"courses offered",
            r"what are the available courses",
            r"what are your courses",
            r"which courses are available",
            r"tell me about your courses"
        ),

        "admission_process": (
            r"how can i apply(?: for admission)?",
            r"how do i apply(?: for admission)?",
            r"how to apply(?: for admission)?",
            r"how (?:can i|do i|to) take admission",
            r"what is the admission process",
            r"admission process",
            r"how to get admission"
        ),

        "admission_documents": (
            r"admission documents",
            r"documents required for admission",
            r"what documents are required for admission"
        ),

        "dotnet_overview": (
            r"what is dot net institute",
            r"tell me about dot net institute",
            r"about dot net institute",
            r"what is dotnet institute",
            r"tell me about dotnet institute"
        ),

        "course_fees": (
            r"course fees",
            r"what are the course fees",
            r"what is the fee structure",
            r"fee structure"
        ),

        "dotnet_placements": (
            r"do you provide placements",
            r"does dot net provide placements",
            r"do you offer placement assistance"
        ),

        "course_certificates": (
            r"do you provide certificates",
            r"will i get a certificate"
        ),

        "class_timings": (
            r"what are the class timings",
            r"class timings",
            r"what are your class timings"
        )
    }

    COMPLEX_PATTERNS = (
        r"\bcompare\b",
        r"\bcomparison\b",
        r"\bdifference between\b",
        r"\bversus\b",
        r"\bvs\b",
        r"\bwhich course is best\b",
        r"\bbest course for\b",
        r"\bwhich course should\b",
        r"\brecommend\b",
        r"\bmost suitable\b",
        r"\bhelp me choose\b",
        r"\bwhich is better\b"
    )

    def __init__(self, knowledge_base):

        self.intent_index = {}

        self.question_index = defaultdict(set)

        self.course_aliases = {}

        self._build_indexes(knowledge_base)

        self._discover_courses()

    @staticmethod
    def normalize(text):

        text = str(text).casefold()

        text = re.sub(
            r"[\W_]+",
            " ",
            text
        )

        return " ".join(text.split())

    @staticmethod
    def contains_phrase(text, phrase):

        return bool(
            re.search(
                rf"(?<!\w){re.escape(phrase)}(?!\w)",
                text
            )
        )

    def _is_allowed_intent(self, intent):

        return (
            intent not in self.EXCLUDED_INTENTS
            and not intent.startswith("ask_student_")
        )

    def _build_indexes(self, knowledge_base):

        for item in knowledge_base:

            intent = item.get("intent", "")

            answer = item.get("answer", "")

            if not isinstance(intent, str):
                continue

            intent = intent.strip().lower()

            if not intent:
                continue

            if not isinstance(answer, str):
                continue

            if not answer.strip():
                continue

            if not self._is_allowed_intent(intent):
                continue

            if intent in self.intent_index:
                raise ValueError(
                    f"Duplicate KB intent: {intent}"
                )

            self.intent_index[intent] = item

            variants = item.get(
                "question_variants", []
            )

            if isinstance(variants, str):
                variants = [variants]

            for variant in variants:

                if not isinstance(variant, str):
                    continue

                normalized = self.normalize(variant)

                if normalized:

                    self.question_index[
                        normalized
                    ].add(intent)

    def _discover_courses(self):

        for intent in self.intent_index:

            if not intent.endswith("_overview"):
                continue

            course = intent.removesuffix(
                "_overview"
            )

            if course == "dotnet":
                continue

            alias = course.replace("_", " ")

            self.course_aliases[alias] = course

        additional_aliases = {

            "adca pro": "adca",

            "advanced diploma in computer applications":
                "adca",

            "professional diploma in digital marketing":
                "pddm"
        }

        for alias, course in additional_aliases.items():

            if f"{course}_overview" in self.intent_index:

                self.course_aliases[alias] = course

    def detect_courses(self, message):

        normalized = self.normalize(message)

        detected = set()

        for alias, course in self.course_aliases.items():

            if self.contains_phrase(
                normalized, alias
            ):

                detected.add(course)

        return sorted(detected)

    def detect_information_types(self, message):

        normalized = self.normalize(message)

        matches = set()

        for information_type, phrases in (
            self.INFORMATION_TYPES.items()
        ):

            if any(
                self.contains_phrase(
                    normalized, phrase
                )
                for phrase in phrases
            ):

                matches.add(information_type)

        # Prefer specific AI roles over generic roles.

        if "ai_roles" in matches:

            matches.discard("job_roles")

        return sorted(matches)

    def detect_contextual_information_types(
        self,
        message
    ):

        normalized = self.normalize(message)

        if not normalized:
            return []

        # Explicitly mentioned courses are handled
        # by the existing direct retrieval pathway.

        if self.detect_courses(message):
            return []

        information_types = (
            self.detect_information_types(message)
        )

        # Bounded eligibility follow-up questions.

        eligibility_patterns = (

            r"(?:can|could|may) i "
            r"(?:join|apply|enroll|enrol)"
            r"(?: (?:this|the) course)?"
            r"(?: after (?:class )?"
            r"(?:10th|12th|graduation|10|12))?",

            r"am i eligible"
            r"(?: for (?:it|this course|the course))?",

            r"who can join"
            r"(?: (?:this|the) course)?"
        )

        if any(
            re.fullmatch(pattern, normalized)
            for pattern in eligibility_patterns
        ):

            return ["eligibility"]

        # Common contextual factual questions.

        additional_patterns = {

            "duration": (
                r"how long is it",
                r"how long is (?:this|the) course",
                r"how long does it take",
                r"how long will it take"
            ),

            "fees": (
                r"how much does it cost",
                r"how much is it",
                r"how much does (?:this|the) course cost"
            ),

            "learning_mode": (
                r"is it available online",
                r"is it online or offline",
                r"can i study it online"
            ),

            "certification": (
                r"does it include a certificate",
                r"will i get a certificate "
                r"after (?:it|this course|the course)"
            )
        }

        for information_type, patterns in (
            additional_patterns.items()
        ):

            if any(
                re.fullmatch(pattern, normalized)
                for pattern in patterns
            ):

                return [information_type]

        if not information_types:
            return []

        # Construct factual phrases from the existing
        # information type configuration.

        phrases = sorted(
            {
                phrase
                for information_type in information_types
                for phrase in self.INFORMATION_TYPES[
                    information_type
                ]
            },
            key=len,
            reverse=True
        )

        phrase_pattern = "|".join(
            re.escape(phrase)
            for phrase in phrases
        )

        # Support single and multiple factual attributes.

        attributes = (
            rf"(?:{phrase_pattern})"
            rf"(?: and (?:{phrase_pattern}))*"
        )

        contextual_patterns = (

            rf"{attributes}",

            rf"what about (?:its |the )?"
            rf"{attributes}",

            rf"and (?:its |the )?"
            rf"{attributes}",

            rf"(?:what is|what are) "
            rf"(?:its |the )?"
            rf"{attributes}",

            rf"tell me about "
            rf"(?:its |the )?"
            rf"{attributes}",

            rf"explain "
            rf"(?:its |the )?"
            rf"{attributes}",

            rf"describe "
            rf"(?:its |the )?"
            rf"{attributes}",

            rf"(?:its |this course s )"
            rf"{attributes}",

            rf"(?:what is |what are |tell me about )?"
            rf"(?:the )?{attributes} "
            rf"of (?:it|this course|the course)",

            rf"(?:what is |what are )?"
            rf"(?:this|the) course s "
            rf"{attributes}"
        )

        if any(
            re.fullmatch(pattern, normalized)
            for pattern in contextual_patterns
        ):

            return information_types

        return []

    def is_complex_query(self, message):

        normalized = self.normalize(message)

        if len(self.detect_courses(message)) > 1:
            return True

        return any(

            re.search(pattern, normalized)

            for pattern in self.COMPLEX_PATTERNS
        )

    def get_intent(self, intent):

        return self.intent_index.get(intent)

    def find_exact_match(self, message):

        normalized = self.normalize(message)

        intents = self.question_index.get(
            normalized, set()
        )

        if len(intents) != 1:
            return None

        intent = next(iter(intents))

        return self.get_intent(intent)

    def _resolve_course_intent(
        self,
        course,
        information_type
    ):

        suffixes = self.SUFFIX_MAPPING.get(

            information_type,

            (information_type,)
        )

        for suffix in suffixes:

            intent = f"{course}_{suffix}"

            item = self.get_intent(intent)

            if item:
                return item

        # General fee guidance is allowed when
        # course-specific fees are unavailable.

        if information_type == "fees":

            return self.get_intent("course_fees")

        return None

    def _is_overview_query(
        self,
        message,
        course
    ):

        normalized = self.normalize(message)

        aliases = [

            alias

            for alias, identifier
            in self.course_aliases.items()

            if identifier == course
        ]

        for alias in aliases:

            escaped = re.escape(alias)

            patterns = (

                rf"{escaped}(?: ai)?",

                rf"what is {escaped}(?: ai)?",

                rf"tell me about {escaped}(?: ai)?",

                rf"explain {escaped}(?: ai)?",

                rf"give me an overview of "
                rf"{escaped}(?: ai)?",

                rf"about {escaped}(?: ai)?",

                rf"{escaped}(?: ai)? course"
            )

            if any(

                re.fullmatch(pattern, normalized)

                for pattern in patterns
            ):

                return True

        return False

    def resolve(self, message):

        normalized = self.normalize(message)

        if not normalized:
            return None

        # Complex questions must not be reduced
        # to a single factual KB answer.

        if self.is_complex_query(message):
            return None

        courses = self.detect_courses(message)

        information_types = (
            self.detect_information_types(message)
        )

        # Multiple requested information types
        # require additional response handling.

        if len(information_types) > 1:
            return None

        # Exact question matching.

        exact_match = self.find_exact_match(message)

        if exact_match:

            intent = exact_match["intent"]

            if courses:

                course = courses[0]

                if intent.startswith(f"{course}_"):
                    return exact_match

                if (
                    intent == "course_fees"
                    and information_types == ["fees"]
                ):

                    return exact_match

            else:

                return exact_match

        # Course-specific factual queries.

        if len(courses) == 1:

            course = courses[0]

            if len(information_types) == 1:

                return self._resolve_course_intent(

                    course,

                    information_types[0]
                )

            if self._is_overview_query(
                message, course
            ):

                return self.get_intent(
                    f"{course}_overview"
                )

            return None

        # General institute-level questions.

        for intent, patterns in (
            self.GENERAL_PATTERNS.items()
        ):

            if any(

                re.fullmatch(pattern, normalized)

                for pattern in patterns
            ):

                return self.get_intent(intent)

        return None
    
    def get_course_from_intent(self, intent):

        if not isinstance(intent, str):
            return None

        intent = intent.strip().lower()

        known_courses = sorted(
            set(self.course_aliases.values()),
            key=len,
            reverse=True
        )

        for course in known_courses:

            if intent.startswith(f"{course}_"):
                return course

        return None

    
    def get_course_overview(self, course):

        return self.get_intent(
            f"{course}_overview"
        )

    def get_course_information(
        self,
        course,
        information_type
    ):

        if information_type == "overview":
            return self.get_course_overview(course)

        suffixes = self.SUFFIX_MAPPING.get(
            information_type,
            (information_type,)
        )

        for suffix in suffixes:

            item = self.get_intent(
                f"{course}_{suffix}"
            )

            if item:
                return item

        return None

    def retrieve_multiple(
        self,
        courses,
        information_types=None
    ):

        information_types = (
            information_types or ["overview"]
        )

        matched_items = []
        missing_items = []
        seen_intents = set()

        for course in dict.fromkeys(courses):

            for information_type in dict.fromkeys(
                information_types
            ):

                item = self.get_course_information(
                    course,
                    information_type
                )

                if not item:

                    missing_items.append({
                        "course": course,
                        "information_type": information_type
                    })

                    continue

                intent = item["intent"]

                if intent in seen_intents:
                    continue

                seen_intents.add(intent)

                matched_items.append({
                    "course": course,
                    "information_type": information_type,
                    "intent": intent,
                    "answer": item["answer"]
                })

        return {
            "matched_items": matched_items,
            "missing_items": missing_items
        }
