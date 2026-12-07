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
class ChatService:

    # LOAD PRODUCTION KB
    loader = KBLoader(
        str(settings.KB_PATH)
    )

    knowledge_base = (
        loader.load_all_kb()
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

        intent = (
            matched_item.get(
                "intent",
                ""
            )
        )

        course_mapping = {

            "pddm_overview":
                "PDDM + AI",

            "adca_overview":
                "ADCA + AI",

            "cbc_overview":
                "CBC + AI",

            "cdtp_overview":
                "CDTP + AI",

            "dca_overview":
                "DCA + AI",

            "graphic_designing_overview":
                "Graphic Designing"
        }

        if intent in (
            course_mapping
        ):

            ChatService.session_courses[
                session_id
            ] = (

                course_mapping[
                    intent
                ]
            )


    @staticmethod
    def is_course_followup(
        message: str
    ):

        keywords = [

            "benefits",

            "placements",

            "placement",

            "placement opportunities",

            "jobs",

            "job opportunities",

            "career opportunities",

            "career",

            "fees",

            "fee",

            "duration",

            "eligibility",

            "certification",

            "internship",

            "internships"
        ]

        message = (
            message
            .lower()
            .strip()
        )

        return any(

            keyword in message

            for keyword in keywords
        )
    @staticmethod
    def enhance_course_query(

        session_id: str,

        message: str
    ):

        course = (

            ChatService
            .session_courses
            .get(
                session_id
            )
        )

        if not course:

            return message

        enhanced_query = (

            f"{message} "
            f"of "
            f"{course}"
        )

        return enhanced_query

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
    def is_follow_up_question(
        message: str
    ):

        follow_up_phrases = [

            "more details",

            "tell me more",

            "tell me more about it",

            "tell me more about",

            "can you tell me more",

            "can you tell me more about it",

            "more information",

            "additional information",

            "additional details",

            "explain",

            "explain more",

            "elaborate",

            "can you elaborate",

            "what about fees",

            "what about placements",

            "what about eligibility",

            "what about duration",

            "what about certification",

            "what about internships",

            "what about jobs",

            "what about it",

            "fees",

            "placements",

            "duration",

            "eligibility",

            "certification",

            "internship",

            "jobs",

            "can you tell more",

            "tell more",

            "more about it",

            "more about",

            "i need more information",

            "i am not convinced",

            "convince me",

            "why should i choose this course",

            "why should i choose this",

            "why should i choose it",

            "is it worth it",

            "convince me",

            "more details",

            "more information",

            "additional information",

            "what else",

            "what makes it different",

            "can you explain further"

        ]

        message = (
            message
            .lower()
            .strip()
        )

        return any(

            phrase in message

            for phrase in follow_up_phrases
        )
        
    @staticmethod
    def enhance_with_context(

        session_id: str,

        message: str
    ):

        context = (
            ChatService
            .session_contexts
            .get(
                session_id
            )
        )

        if not context:

            return message

        last_intent = (
            context.get(
                "last_intent"
            )
        )

        if not last_intent:

            return message

        enhanced_message = (

            f"{message} "
            f"related to "
            f"{last_intent}"
        )

        return enhanced_message
        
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
    def requires_rag_response(
        message: str
    ):

        message = message.lower()

        rag_keywords = [

            "help me",

            "career",

            "future",

            "opportunity",

            "opportunities",

            "become",

            "compare",

            "difference",

            "benefit",

            "advantages",

            "suitable",

            "best course",

            "which course",

            "recommend",

            "job role",

            "career path",

            "how will",

            "can i",

            "should i",
            
            "more details",
            "tell me more",
            "explain",
            "elaborate"
        ]

        return any(

            keyword in message

            for keyword in rag_keywords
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
        
        # D5.7 CONTEXT-AWARE FOLLOW UPS

        if (
            ChatService
            .is_follow_up_question(
                message
            )
        ):

            context = (
                ChatService
                .session_contexts
                .get(
                    session_id
                )
            )

            if context:

                rag_answer = (
                    RagService
                    .generate_answer(

                        question=message,

                        context=context.get(
                            "last_answer",
                            ""
                        )
                    )
                )

                response = {

                    "success": True,

                    "response_type":
                        "context_rag_answer",

                    "user_message":
                        message,

                    "bot_response":
                        rag_answer,

                    "source":
                        "conversation_memory"
                }

                ChatService.save_chat_history(
                    message,
                    response
                )

                return response
            
        if (
            ChatService
            .is_course_followup(
                message
            )
        ):

            message = (
                ChatService
                .enhance_course_query(

                    session_id,

                    message
                )
            )

        # GENERATE QUERY EMBEDDING
        query_embedding = (
            EmbeddingService.generate_embedding(
                message
            )
        )

        if (

            session_id in

            ChatService.completed_sessions

            and

            ChatService.detect_escalation_intent(
                message
            )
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
        if ChatService.detect_escalation_intent(
        message
        ):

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

        # SEARCH FAISS
        search_results = (
            ChatService.faiss_service.search(
                query_embedding,
                top_k=3
            )
        )

        # NO RESULTS
        if not search_results:

            response = {

                "success": False,

                "response_type":
                    "fallback",

                "bot_response": (
                    "I could not understand "
                    "your question."
                ),

                "source":
                    "fallback_system"
            }

            ChatService.save_chat_history(
                message,
                response
            )

            return response

        # BEST RESULT
        best_result = search_results[0]

        best_match_index = (
            best_result["index"]
        )

        distance = (
            best_result["distance"]
        )

        matched_item = (
            ChatService.knowledge_base[
                best_match_index
            ]
        )

        confidence = round(
            1 / (1 + distance),
            4
        )

        # HIGH CONFIDENCE
        if distance <= (
            ChatService.HIGH_CONFIDENCE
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
            if (
                ChatService
                .requires_rag_response(
                    message
                )
            ):

                context_items = []

                for result in search_results:

                    index = result["index"]

                    item = (
                        ChatService
                        .knowledge_base[
                            index
                        ]
                    )

                    context_items.append(

                        f"Intent: {item.get('intent', '')}\n"
                        f"Answer: {item.get('answer', '')}"
                    )

                context = "\n\n".join(
                    context_items
                )

                rag_answer = (
                    RagService
                    .generate_answer(

                        question=message,

                        context=context
                    )
                )
                
                response = {

                    "success": True,

                    "response_type":
                        "rag_answer",

                    "confidence":
                        confidence,

                    "distance":
                        round(
                            distance,
                            4
                        ),

                    "user_message":
                        message,

                    "bot_response":
                        rag_answer,

                    "source":
                        "rag_system",

                    "escalation_required":
                        False
                }

            else:

                response = {

                    "success": True,

                    "response_type":
                        "kb_answer",

                    "confidence":
                        confidence,

                    "distance":
                        round(
                            distance,
                            4
                        ),

                    "intent":
                        matched_item.get(
                            "intent",
                            "unknown"
                        ),

                    "user_message":
                        message,

                    "bot_response":
                        matched_item[
                            "answer"
                        ],

                    "source":
                        "knowledge_base",

                    "escalation_required":
                        False
                }

        elif distance <= (
            ChatService.MEDIUM_CONFIDENCE
        ):

            context_items = []

            for result in search_results:

                index = result["index"]

                item = (
                    ChatService
                    .knowledge_base[
                        index
                    ]
                )

                context_items.append(

                    f"Intent: {item.get('intent', '')}\n"
                    f"Answer: {item.get('answer', '')}"
                )

            context = "\n\n".join(
                context_items
            )

            rag_answer = (
                RagService
                .generate_answer(

                    question=message,

                    context=context
                )
            )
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

                "response_type":
                    "rag_answer",

                "confidence":
                    confidence,

                "distance":
                    round(
                        distance,
                        4
                    ),

                "user_message":
                    message,

                "bot_response":
                    rag_answer,

                "source":
                    "rag_system",

                "escalation_required":
                    False
            }

        elif distance <= (
            ChatService.LOW_CONFIDENCE
        ):
            '''ChatService.lead_collection_sessions[
                session_id
            ] = {

                "state":
                    "awaiting_name"
            }'''

            response = {

                "success": False,

                "response_type":
                    "soft_fallback",

                "confidence":
                    confidence,

                "distance":
                    round(
                        distance,
                        4
                    ),

                "user_message":
                    message,

                "bot_response":
                    ChatService.generate_escalation_response(),

                "source":
                    "fallback_system",

                "escalation_required":
                    True,

                "recommended_action":
                    "connect_counselor"
            }

        else:
            
            response = {

                "success": False,

                "response_type":
                    "hard_fallback",

                "confidence":
                    confidence,

                "distance":
                    round(
                        distance,
                        4
                    ),

                "user_message":
                    message,

                "bot_response":
                    (
                        "This query appears unrelated "
                        "to DOT-NET Institute services.\n\n"
                        "If you were trying to ask about "
                        "our courses, admissions, placements, "
                        "or career guidance, please contact "
                        "our counselor for assistance."
                    ),

                "source":
                    "fallback_system",

                "escalation_required":
                    True,

                "recommended_action":
                    "connect_counselor"
            }

        ChatService.save_chat_history(
            message,
            response
        )

        return response