from email.mime import message
from app.core.config.settings import settings
from app.services.kb_loader import (
    KBLoader
)

from app.services.embeddings.embedding_service import (
    EmbeddingService
)

from app.services.vector_db.faiss_service import (
    FAISSService
)

from app.services.chat.chat_history_service import (
    ChatHistoryService
)

import re

from app.services.leads.lead_service import (
    LeadService
)

from app.services.llm.rag_service import (
    RagService
)

from pydantic import ValidationError, TypeAdapter

from app.database.schemas.lead_schema import InternalLeadCreateRequest
import logging
from app.core.session.session_manager import session_manager
logger = logging.getLogger(__name__)

from app.services.retrieval.intent_retrieval_service import (
    IntentRetrievalService
)
from app.services.chat.response_router import (
    ResponseRouter,
    ResponseRoute
)
class ChatService:

    # LOAD PRODUCTION KB
    loader = KBLoader(
        str(settings.KB_PATH)
    )

    knowledge_base = (
        loader.load_all_kb()
    )

    intent_retrieval = IntentRetrievalService(
        knowledge_base
    )
    response_router = ResponseRouter(
        intent_retrieval
    )

    logger.info(
        "Total loaded documents: %d",
        len(knowledge_base)
    )

    embeddings = []

    # CREATE EMBEDDINGS
    for item in knowledge_base:

        intent = item.get(
            "intent",
            ""
        )

        question_variants = " ".join(
            item.get(
                "question_variants",
                []
            )
        )

        answer = item.get(
            "answer",
            ""
        )

        tags = " ".join(
            item.get(
                "tags",
                []
            )
        )

        combined_text = f"""
        Intent: {intent}
        Questions: {question_variants}
        Tags: {tags}
        Answer: {answer}
        """

        embedding = (
            EmbeddingService.generate_embedding(
                combined_text
            )
        )

        embeddings.append(
            embedding
        )

    # INITIALIZE FAISS
    faiss_service = FAISSService()

    faiss_service.create_index(
        embeddings
    )

    # D4 CONFIDENCE THRESHOLDS
    HIGH_CONFIDENCE = 1.0
    MEDIUM_CONFIDENCE = 1.25
    LOW_CONFIDENCE = 1.6

    lead_collection_sessions = session_manager.lead_collection_sessions
    session_contexts = session_manager.session_contexts
    session_courses = session_manager.session_courses
    completed_sessions = session_manager.completed_sessions

    @staticmethod
    def update_course_context(
        session_id: str,
        matched_item: dict
    ):

        intent = matched_item.get(
            "intent",
            ""
        )

        course = (
            ChatService.intent_retrieval
            .get_course_from_intent(intent)
        )

        if course:

            ChatService.session_courses[
                session_id
            ] = course

    @staticmethod
    def apply_course_context_transition(
        session_id: str,
        message: str,
        decision
    ):

        explicit_courses = (
            ChatService.intent_retrieval
            .detect_courses(message)
        )

        # Counselor requests retain their existing
        # lead collection behavior.

        if decision.route == ResponseRoute.ESCALATION:
            return

        # Multiple courses or personalized guidance
        # invalidate a single active course.

        if (
            len(explicit_courses) > 1
            or decision.route in {
                ResponseRoute.KB_COMPARISON,
                ResponseRoute.CAREER_GUIDANCE
            }
            or decision.reason == "comparison_courses_missing"
        ):

            ChatService.session_courses.pop(
                session_id,
                None
            )

            ChatService.session_contexts.pop(
                session_id,
                None
            )

            return

        # An explicitly requested course takes priority
        # over the previously active course.

        if len(explicit_courses) == 1:

            new_course = explicit_courses[0]

            previous_course = (
                ChatService.session_courses.get(
                    session_id
                )
            )

            if new_course != previous_course:

                # Prevent reuse of the previous
                # course's answer as conversation context.

                ChatService.session_contexts.pop(
                    session_id,
                    None
                )

            ChatService.session_courses[
                session_id
            ] = new_course

    @staticmethod
    def is_valid_phone(
        phone_number: str
    ):

        return bool(
            re.fullmatch(
                r"\d{10}",
                phone_number
            )
        )
    
    @staticmethod
    def update_session_context(
        session_id: str,
        matched_item: dict,
        user_message: str
    ):

        ChatService.session_contexts[session_id] = {

            "last_intent": matched_item.get("intent"),

            "last_answer": matched_item.get("answer")
        }
        
    @staticmethod
    def process_lead_collection(

        session_id: str,

        message: str
    ):

        session = (
            ChatService
            .lead_collection_sessions[
                session_id
            ]
        )

        state = session["state"]
        message = message.strip()

        field_mapping = {
            "awaiting_name": (
                "full_name",
                "Please enter a name between 2 and 100 characters."
            ),
            "awaiting_phone": (
                "phone_number",
                "Please enter a valid 10-digit Indian mobile number."
            ),
            "awaiting_qualification": (
                "qualification",
                "Please enter a qualification within 150 characters."
            ),
            "awaiting_career_goal": (
                "career_goal",
                "Please enter a career goal within 200 characters."
            ),
            "awaiting_course": (
                "course_interest",
                "Please enter a course name within 150 characters."
            )
        }

        if state in field_mapping:

            field_name, error_message = field_mapping[state]

            field = InternalLeadCreateRequest.model_fields[
                field_name
            ]

            try:
                adapter = TypeAdapter(
                    field.rebuild_annotation()
                )

                message = adapter.validate_python(
                    message,
                    strict=True
                )

            except ValidationError:

                return {
                    "success": False,
                    "response_type": "lead_collection",
                    "bot_response": error_message
                }

        if state == "awaiting_name":

            session["full_name"] = message

            session["state"] = (
                "awaiting_phone"
            )

            return {

                "success": True,

                "response_type":
                    "lead_collection",

                "bot_response":
                    "Thank you. Please provide your 10-digit mobile number."
            }

        elif state == "awaiting_phone":


            session["phone_number"] = (
                message
            )

            session["state"] = (
                "awaiting_qualification"
            )

            return {

                "success": True,

                "response_type":
                    "lead_collection",

                "bot_response":
                    (
                        "Thank you.\n\n"
                        "Please provide your highest qualification.\n\n"
                        "Examples:\n"
                        "• 12th Pass\n"
                        "• Graduate\n"
                        "• B.Tech CSE\n"
                        "• Working Professional"
                    )
            }

        elif state == "awaiting_qualification":

            session["qualification"] = (
                message
            )

            session["state"] = (
                "awaiting_career_goal"
            )

            return {

                "success": True,

                "response_type":
                    "lead_collection",

                "bot_response":
                    (
                        "Thank you.\n\n"
                        "What is your primary career goal?\n\n"
                        "Examples:\n"
                        "• AI Engineer\n"
                        "• Data Scientist\n"
                        "• Graphic Designer\n"
                        "• Digital Marketer\n"
                        "• Software Developer"
                    )
            }

        elif state == "awaiting_career_goal":

            session["career_goal"] = (
                message
            )

            session["state"] = (
                "awaiting_course"
            )

            return {

                "success": True,

                "response_type":
                    "lead_collection",

                "bot_response":
                    (
                        "Thank you.\n\n"
                        "Please provide your course of interest."
                    )
            }

        elif state == "awaiting_course":

            session["course_interest"] = (
                message
            )

            lead = (
                LeadService.create_lead(

                    full_name=session[
                        "full_name"
                    ],

                    phone_number=session[
                        "phone_number"
                    ],

                    course_interest=session[
                        "course_interest"
                    ],

                    qualification=session[
                        "qualification"
                    ],

                    career_goal=session[
                        "career_goal"
                    ]
                )
            )
            ChatService.completed_sessions[session_id] = {
                "lead_id": lead.lead_id
            }

            del ChatService.lead_collection_sessions[
                session_id
            ]

            return {

                "success": True,

                "response_type":
                    "lead_created",

                "lead_id":
                    lead.lead_id,

                "bot_response":
                    (
                        "Thank you for providing your details.\n\n"
                        "Your information has been successfully submitted to our counseling team.\n\n"
                        "Our counselors will contact you shortly with personalized guidance based on your qualification, career goals, and course interests.\n\n"
                        "You may also contact them directly:\n\n"
                        "📞 9555871895\n"
                        "📞 8130418323\n"
                        "📞 9871876405\n"
                        "📞 9667743781\n\n"
                        "Working Hours:\n"
                        "9:00 AM – 7:00 PM"
                    )
            }

    @staticmethod
    def generate_clarification_response():

        return (
            "I'm not completely sure which "
            "course or topic you're referring to.\n\n"
            "Could you please specify whether "
            "you are asking about:\n"
            "- Digital Marketing\n"
            "- Graphic Designing\n"
            "- AI Courses\n"
            "- Diploma Courses\n"
            "- Certificate Courses\n"
            "- English Courses\n"
            "- Placements\n"
            "- Fees\n"
            "- Admissions"
        )

    @staticmethod
    def generate_admission_response():

        return (
            "Thank you for your interest in "
            "DOT-NET Institute.\n\n"
            "Our admission counselors would be "
            "happy to assist you regarding:\n"
            "- Course Selection\n"
            "- Admission Process\n"
            "- Fee Structure\n"
            "- Placements & Career Opportunities\n\n"
            "To connect you with the most "
            "appropriate counselor, I need a "
            "few details.\n\n"

            "Let's start with your full name."

        )


    @staticmethod
    def generate_career_guidance_response():

        return (
            "Choosing the right course is an "
            "important career decision.\n\n"
            "Our counselors can guide you based "
            "on your educational background, "
            "interests, and career goals.\n\n"
            "To connect you with the most "
            "appropriate counselor, I need a "
            "few details.\n\n"

            "Let's start with your full name."
        )


    @staticmethod
    def generate_general_counselor_response():

        return (
            "Thank you for your interest in "
            "DOT-NET Institute.\n\n"
            "Our counselors would be happy to "
            "assist you with course selection, "
            "admissions, fees, placements, "
            "certifications, and career guidance.\n\n"
            "To connect you with the most "
            "appropriate counselor, I need a "
            "few details.\n\n"

            "Let's start with your full name."
        )
    
    @staticmethod
    def generate_escalation_response():

        return (
            "Thank you for your interest in "
            "DOT-NET Institute.\n\n"
            "Our counselors would be happy to "
            "assist you with course selection, "
            "admissions, fees, placements, "
            "certifications, and career guidance.\n\n"
            "To connect you with the most "
            "appropriate counselor, I need a "
            "few details.\n\n"

            "Let's start with your full name."
        )
    
    @staticmethod
    def generate_greeting_response():

        return (
            "Hello! 👋\n\n"
            "Welcome to DOT-NET Institute.\n\n"
            "I can assist you with:\n"
            "• Courses\n"
            "• Admissions\n"
            "• Fees Structure\n"
            "• Placements\n"
            "• Career Guidance\n\n"
            "How may I help you today?"
        )
        
    @staticmethod
    def detect_greeting_intent(
        message: str
    ):

        greetings = [

            "hi",
            "hello",
            "hey",
            "good morning",
            "good afternoon",
            "good evening",
            "hii",
            "helo"
        ]

        message = message.lower().strip()

        return any(

            greeting == message

            for greeting in greetings
        )
        
    @staticmethod
    def generate_gratitude_response():

        return (
            "You're welcome! 😊\n\n"
            "I'm glad I could assist you.\n\n"
            "If you have any questions about "
            "courses, admissions, placements, "
            "or career opportunities, feel free "
            "to ask."
        )
    
    @staticmethod
    def generate_goodbye_response():

        return (
            "Thank you for visiting "
            "DOT-NET Institute. 😊\n\n"
            "We wish you success in your "
            "learning and career journey.\n\n"
            "Feel free to return anytime "
            "if you need assistance."
        )

    @staticmethod
    def detect_gratitude_intent(
        message: str
    ):

        gratitude_keywords = [

            "thanks",
            "thank you",
            "thankyou",
            "thx",
            "ty"
        ]

        message = (
            message
            .lower()
            .strip()
        )

        return any(

            keyword == message

            for keyword in gratitude_keywords
        )
    @staticmethod
    def detect_goodbye_intent(
        message: str
    ):

        goodbye_keywords = [

            "bye",
            "goodbye",
            "see you",
            "see ya",
            "take care"
        ]

        message = (
            message
            .lower()
            .strip()
        )

        return any(

            keyword == message

            for keyword in goodbye_keywords
        )

    @staticmethod
    def detect_escalation_intent(
        message: str
    ):

        escalation_keywords = [

            "counselor",
            "counsellor",
            "call me",
            "contact me",
            "talk to someone",
            "speak to someone",

            "admission guidance",
            "career guidance",

            "can someone call me",

            "i want admission",
            "i want to join",

            "connect me to a counselor",
            "connect me to counsellor",

            "i need a counselor",
            "i need a counsellor",

            "i want counseling",
            "i want counselling",


            "contact counselor",
            "contact counsellor",

            "counselor contact",
            "counsellor contact",

            "counselor number",
            "counsellor number",

            "contact details",

            "contact information",

            "phone number",

            "contact me",

            "call me",

            "speak to someone",

            "talk to someone",

            "admission help",

            "admission support",

            "can someone call me",

            "i want admission",

            "i am interested",

            "i want to join"
        ]

        message = message.lower()

        return any(
            keyword in message
            for keyword in escalation_keywords
        )

    @staticmethod
    def classify_escalation_intent(
        message: str
    ):

        message = message.lower()

        if any(
            keyword in message
            for keyword in [

                "admission",
                "join",
                "enroll",
                "enrol",
                "registration",
                "apply"
            ]
        ):
            return "admission"

        if any(
            keyword in message
            for keyword in [

                "career guidance",
                "career counselling",
                "career counseling"
            ]
        ):
            return "career_guidance"

        return "general"

    @staticmethod
    def save_chat_history(
        message: str,
        response: dict
    ):

        try:

            response_type = response.get(
                "response_type",
                "unknown"
            )

            if response_type in {
                "lead_collection",
                "lead_created"
            }:

                message = "[LEAD_COLLECTION_MESSAGE]"

            ChatHistoryService.save_chat(

                user_message=message,

                bot_response=response.get(
                    "bot_response",
                    ""
                ),

                response_type=response_type,

                confidence=response.get(
                    "confidence",
                    0.0
                )
            )

        except Exception as error:

            logger.error(
                "Chat history save failed: %s",
                type(error).__name__
            )
            

    @staticmethod
    def generate_direct_kb_response(
        message: str,
        session_id: str,
        matched_item: dict
    ):

        ChatService.update_session_context(

            session_id,

            matched_item,

            message
        )

        ChatService.update_course_context(

            session_id,

            matched_item
        )

        response = {

            "success": True,

            "response_type": "kb_answer",

            "intent": matched_item.get(
                "intent", "unknown"
            ),

            "user_message": message,

            "bot_response": matched_item["answer"],

            "source": "knowledge_base",

            "retrieval_method": "intent_matching",

            "escalation_required": False
        }

        ChatService.save_chat_history(
            message,
            response
        )

        return response

    @staticmethod
    def generate_routed_response(
        message: str,
        response_type: str,
        bot_response: str,
        source: str,
        success: bool = True
    ):

        response = {
            "success": success,
            "response_type": response_type,
            "user_message": message,
            "bot_response": bot_response,
            "source": source,
            "escalation_required": False
        }

        ChatService.save_chat_history(
            message,
            response
        )

        return response

    @staticmethod
    def generate_multi_kb_response(
        message: str,
        decision
    ):

        result = (
            ChatService.intent_retrieval.retrieve_multiple(
                courses=decision.courses,
                information_types=decision.information_types
            )
        )

        matched_items = result["matched_items"]
        missing_items = result["missing_items"]

        response_parts = []

        if decision.route == ResponseRoute.KB_COMPARISON:

            response_parts.append(
                "Here is the available information "
                "for the courses you requested:"
            )

        else:

            response_parts.append(
                "Here is the requested course information:"
            )

        for item in matched_items:

            course = (
                item["course"]
                .replace("_", " ")
                .upper()
            )

            information_type = (
                item["information_type"]
                .replace("_", " ")
                .title()
            )

            response_parts.append(
                f"{course} - {information_type}\n"
                f"{item['answer']}"
            )

        if missing_items:

            missing_details = []

            for item in missing_items:

                course = (
                    item["course"]
                    .replace("_", " ")
                    .upper()
                )

                information_type = (
                    item["information_type"]
                    .replace("_", " ")
                )

                missing_details.append(
                    f"- {course}: {information_type}"
                )

            response_parts.append(
                "The following information is not "
                "available in our current knowledge base:\n"
                + "\n".join(missing_details)
            )

        if not matched_items:

            response_parts.append(
                "You may contact an admission counselor "
                "for further information."
            )

        return ChatService.generate_routed_response(
            message=message,
            response_type="kb_answer" if matched_items else "fallback",
            bot_response="\n\n".join(response_parts),
            source="knowledge_base",
            success=bool(matched_items)
        )

    @staticmethod
    def generate_contextual_rag_response(
        message: str,
        decision
    ):

        context_parts = []
        seen_intents = set()

        for item in decision.context_items:

            intent = item.get("intent", "")

            indexed_item = (
                ChatService.intent_retrieval.get_intent(
                    intent
                )
            )

            if not indexed_item:
                continue

            matched_course = (
                ChatService.intent_retrieval
                .get_course_from_intent(intent)
            )

            if matched_course not in decision.courses:
                continue

            if intent in seen_intents:
                continue

            seen_intents.add(intent)

            context_parts.append(
                f"Intent: {intent}\n"
                f"Answer: {indexed_item['answer']}"
            )

        if not context_parts:

            return ChatService.generate_routed_response(
                message=message,
                response_type="fallback",
                bot_response=(
                    "I could not find sufficient "
                    "course-specific information "
                    "to answer your question."
                ),
                source="fallback_system",
                success=False
            )

        course_name = (
            decision.courses[0]
            .replace("_", " ")
            .upper()
        )

        context = "\n\n".join(context_parts)

        rag_answer = RagService.generate_answer(
            question=(
                f"Course under discussion: {course_name}\n"
                f"Student question: {message}"
            ),
            context=context
        )

        if not RagService.is_valid_answer(rag_answer):

            return ChatService.generate_routed_response(
                message=message,
                response_type="fallback",
                bot_response=RagService.FALLBACK_RESPONSE,
                source="fallback_system",
                success=False
            )

        return ChatService.generate_routed_response(
            message=message,
            response_type="rag_answer",
            bot_response=rag_answer,
            source="rag_system"
        )

    @staticmethod
    def filter_semantic_results(
        search_results,
        decision
    ):

        filtered_results = []

        allowed_intents = set()

        # Restrict known factual attributes to their
        # corresponding course-specific KB entries.

        if decision.courses and decision.information_types:

            for course in decision.courses:

                for information_type in (
                    decision.information_types
                ):

                    item = (
                        ChatService.intent_retrieval
                        .get_course_information(
                            course,
                            information_type
                        )
                    )

                    if item:
                        allowed_intents.add(
                            item["intent"]
                        )

            if not allowed_intents:
                return []

        for result in search_results:

            if (
                result["distance"]
                > ChatService.MEDIUM_CONFIDENCE
            ):
                continue

            index = result["index"]

            if not 0 <= index < len(
                ChatService.knowledge_base
            ):
                continue

            intent = (
                ChatService.knowledge_base[index]
                .get("intent", "")
            )

            if not ChatService.intent_retrieval.get_intent(
                intent
            ):
                continue

            matched_course = (
                ChatService.intent_retrieval
                .get_course_from_intent(intent)
            )

            # Do not accept course-specific semantic
            # results without an authorized course.

            if matched_course and not decision.courses:
                continue

            # Prevent cross-course retrieval.

            if (
                decision.courses
                and matched_course not in decision.courses
            ):
                continue

            # Restrict known factual attributes.

            if (
                allowed_intents
                and intent not in allowed_intents
            ):
                continue

            filtered_results.append(result)

        return sorted(
            filtered_results,
            key=lambda result: result["distance"]
        )

    @staticmethod
    def process_message(
        message: str,
        session_id: str
    ):

        if (
            ChatService
            .detect_greeting_intent(
                message
            )
        ):

            response = {

                "success": True,

                "response_type":
                    "greeting",

                "user_message":
                    message,

                "bot_response":
                    ChatService.generate_greeting_response(),

                "source":
                    "conversation_intelligence"
            }

            ChatService.save_chat_history(
                message,
                response
            )

            return response

        if (
            ChatService
            .detect_gratitude_intent(
                message
            )
        ):

            response = {

                "success": True,

                "response_type":
                    "gratitude",

                "user_message":
                    message,

                "bot_response":
                    ChatService.generate_gratitude_response(),

                "source":
                    "conversation_intelligence"
            }

            ChatService.save_chat_history(
                message,
                response
            )

            return response
        
        if (
            ChatService
            .detect_goodbye_intent(
                message
            )
        ):

            response = {

                "success": True,

                "response_type":
                    "goodbye",

                "user_message":
                    message,

                "bot_response":
                    ChatService.generate_goodbye_response(),

                "source":
                    "conversation_intelligence"
            }

            ChatService.save_chat_history(
                message,
                response
            )

            return response
        if session_id in (
            ChatService
            .lead_collection_sessions
        ):

            response = (
                ChatService
                .process_lead_collection(

                    session_id,

                    message
                )
            )

            ChatService.save_chat_history(
                message,
                response
            )

            return response

        # INTELLIGENT RESPONSE ROUTING

        decision = ChatService.response_router.classify(
            message=message,
            active_course=ChatService.session_courses.get(
                session_id
            )
        )

        ChatService.apply_course_context_transition(
            session_id=session_id,
            message=message,
            decision=decision
        )

        logger.info(
            "Response routing | route=%s | reason=%s",
            decision.route.value,
            decision.reason
        )

        if decision.route == ResponseRoute.DIRECT_KB:

            return ChatService.generate_direct_kb_response(
                message,
                session_id,
                decision.matched_item
            )


        if (

            session_id in

            ChatService.completed_sessions

            and

            decision.route == ResponseRoute.ESCALATION
        ):

            completed_lead = (

                ChatService
                .completed_sessions[
                    session_id
                ]
            )

            response = {

                "success": True,

                "response_type":
                    "lead_already_submitted",

                "user_message":
                    message,

                "bot_response":
                    (
                        f"Thank you, "
                        "Your details have already "
                        "been submitted to our "
                        "counseling team.\n\n"

                        "Our counselors will "
                        "contact you shortly.\n\n"

                        "If you need to update "
                        "your information, please "
                        "contact a counselor directly."
                    ),

                "source":
                    "lead_management"
            }

            return response

        # D6.2 ESCALATION INTENT DETECTION
        if decision.route == ResponseRoute.ESCALATION:

            escalation_type = (
                ChatService.classify_escalation_intent(
                    message
                )
            )
            ChatService.lead_collection_sessions[
                session_id
            ] = {

                "state":
                    "awaiting_name"
            }

            response_map = {

                "admission":
                    ChatService.generate_admission_response(),

                "career_guidance":
                    ChatService.generate_career_guidance_response(),

                "general":
                    ChatService.generate_general_counselor_response()
            }

            response = {

                "success": True,

                "response_type":
                    "lead_collection",

                "escalation_type":
                    escalation_type,

                "user_message":
                    message,

                "bot_response":
                    response_map[
                        escalation_type
                    ],

                "source":
                    "lead_collection_system",

                "escalation_required":
                    True,

                "lead_required":
                    True
            }

            ChatService.save_chat_history(
                message,
                response
            )

            return response


        if decision.route == ResponseRoute.CLARIFICATION:

            return ChatService.generate_routed_response(
                message=message,
                response_type="clarification",
                bot_response=decision.response,
                source="response_router"
            )

        if decision.route == ResponseRoute.CAREER_GUIDANCE:

            return ChatService.generate_routed_response(
                message=message,
                response_type="career_guidance",
                bot_response=decision.response,
                source="response_router"
            )

        if decision.route in {
            ResponseRoute.KB_COMPARISON,
            ResponseRoute.MULTI_INTENT_KB
        }:

            return ChatService.generate_multi_kb_response(
                message,
                decision
            )

        if decision.route == ResponseRoute.FALLBACK:

            return ChatService.generate_routed_response(
                message=message,
                response_type="fallback",
                bot_response=decision.response,
                source="response_router",
                success=False
            )
                
        # Router-authorized contextual synthesis.

        if (
            decision.route == ResponseRoute.CONTROLLED_RAG
            and decision.context_items
        ):

            return (
                ChatService.generate_contextual_rag_response(
                    message=message,
                    decision=decision
                )
            )

        # Semantic retrieval uses the original query.
        # Never append an unapproved session course.

        retrieval_query = message

        # GENERATE QUERY EMBEDDING
        query_embedding = (
            EmbeddingService.generate_embedding(
                retrieval_query
            )
        )

        # SEARCH FAISS
        search_results = ChatService.faiss_service.search(
            query_embedding, top_k=3
        )
        relevant_results = ChatService.filter_semantic_results(
            search_results, decision
        )

        if not relevant_results:
            return ChatService.generate_routed_response(
                message=message,
                response_type="soft_fallback",
                bot_response=(
                    "I could not find sufficiently relevant information "
                    "to answer your question.\n\n"
                    "Please rephrase your question or specify "
                    "the course you are interested in."
                ),
                source="fallback_system",
                success=False
            )

        best_result = relevant_results[0]
        distance = best_result["distance"]
        matched_item = ChatService.knowledge_base[best_result["index"]]
        confidence = round(1 / (1 + distance), 4)

        if (
            decision.route == ResponseRoute.CONTROLLED_RAG
            and distance <= ChatService.HIGH_CONFIDENCE
        ):
            context = "\n\n".join(
                f"Intent: {ChatService.knowledge_base[result['index']]['intent']}\n"
                f"Answer: {ChatService.knowledge_base[result['index']]['answer']}"
                for result in relevant_results
                if result["distance"] <= ChatService.HIGH_CONFIDENCE
            )
            rag_answer = RagService.generate_answer(
                question=message, context=context
            )

            if not RagService.is_valid_answer(rag_answer):

                return ChatService.generate_routed_response(
                    message=message,
                    response_type="fallback",
                    bot_response=RagService.FALLBACK_RESPONSE,
                    source="fallback_system",
                    success=False
                )

            response = {
                "success": True,
                "response_type": "rag_answer",
                "confidence": confidence,
                "distance": round(distance, 4),
                "user_message": message,
                "bot_response": rag_answer,
                "source": "rag_system",
                "escalation_required": False
            }
        elif (
            decision.route == ResponseRoute.SEMANTIC_RETRIEVAL
            and distance <= ChatService.HIGH_CONFIDENCE
        ):
            response = {
                "success": True,
                "response_type": "kb_answer",
                "confidence": confidence,
                "distance": round(distance, 4),
                "intent": matched_item["intent"],
                "user_message": message,
                "bot_response": matched_item["answer"],
                "source": "knowledge_base",
                "retrieval_method": "semantic_matching",
                "escalation_required": False
            }
        else:
            return ChatService.generate_routed_response(
                message=message,
                response_type="clarification",
                bot_response=(
                    "I need a little more information to answer your "
                    "question accurately.\n\n"
                    "Could you please make your question more specific?"
                ),
                source="response_router"
            )

        if response["response_type"] == "kb_answer":

            matched_course = (
                ChatService.intent_retrieval
                .get_course_from_intent(
                    matched_item.get("intent", "")
                )
            )

            active_course = (
                ChatService.session_courses.get(
                    session_id
                )
            )

            # Semantic retrieval must not silently
            # replace an explicitly selected course.

            if (
                matched_course
                and active_course
                and matched_course != active_course
            ):

                return ChatService.generate_routed_response(
                    message=message,
                    response_type="clarification",
                    bot_response=(
                        "Could you please specify which "
                        "course you are asking about so "
                        "I can provide accurate information?"
                    ),
                    source="response_router"
                )

            ChatService.update_session_context(
                session_id,
                matched_item,
                message
            )

        ChatService.save_chat_history(message, response)
        return response
