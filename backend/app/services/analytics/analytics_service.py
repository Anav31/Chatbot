from app.database.database import SessionLocal

from app.database.models.lead_model import Lead

from app.database.models.chat_history_model import (
    ChatHistory
)
from sqlalchemy import func


class AnalyticsService:

    @staticmethod
    def get_overview():

        db = SessionLocal()

        try:

            total_chats = db.query(
                ChatHistory
            ).count()

            total_leads = db.query(
                Lead
            ).count()

            total_escalations = db.query(
                ChatHistory
            ).filter(
                ChatHistory.response_type.in_(
                    [

                        "lead_collection",

                        "escalation_intent",

                        "soft_fallback"
                    ]
                )
            ).count()

            admitted = db.query(
                Lead
            ).filter(
                Lead.status == "admitted"
            ).count()

            conversion_rate = 0

            if total_leads > 0:

                conversion_rate = round(

                    (admitted / total_leads)
                    * 100,

                    2
                )

            return {

                "total_chats":
                    total_chats,

                "total_leads":
                    total_leads,

                "total_escalations":
                    total_escalations,

                "admitted":
                    admitted,

                "conversion_rate":
                    conversion_rate
            }

        finally:

            db.close()
    
    @staticmethod
    def get_course_statistics():

        db = SessionLocal()

        try:

            results = (

                db.query(

                    Lead.course_interest,

                    func.count(
                        Lead.lead_id
                    )
                )

                .group_by(
                    Lead.course_interest
                )

                .all()
            )

            return [

                {

                    "course":
                        course,

                    "lead_count":
                        count
                }

                for course, count
                in results
            ]

        finally:

            db.close()

    @staticmethod
    def get_escalation_statistics():

        db = SessionLocal()

        try:

            lead_collection = db.query(
                ChatHistory
            ).filter(
                ChatHistory.response_type ==
                "lead_collection"
            ).count()

            soft_fallback = db.query(
                ChatHistory
            ).filter(
                ChatHistory.response_type ==
                "soft_fallback"
            ).count()

            hard_fallback = db.query(
                ChatHistory
            ).filter(
                ChatHistory.response_type ==
                "hard_fallback"
            ).count()

            total_escalations = (

                lead_collection +

                soft_fallback +

                hard_fallback
            )

            return {

                "lead_collection":
                    lead_collection,

                "soft_fallback":
                    soft_fallback,

                "hard_fallback":
                    hard_fallback,

                "total_escalations":
                    total_escalations
            }

        finally:

            db.close()

    @staticmethod
    def get_chat_statistics():

        db = SessionLocal()

        try:

            total_chats = db.query(
                ChatHistory
            ).count()

            kb_answers = db.query(
                ChatHistory
            ).filter(
                ChatHistory.response_type ==
                "kb_answer"
            ).count()

            lead_collection = db.query(
                ChatHistory
            ).filter(
                ChatHistory.response_type ==
                "lead_collection"
            ).count()

            soft_fallback = db.query(
                ChatHistory
            ).filter(
                ChatHistory.response_type ==
                "soft_fallback"
            ).count()

            hard_fallback = db.query(
                ChatHistory
            ).filter(
                ChatHistory.response_type ==
                "hard_fallback"
            ).count()

            kb_answer_rate = 0
            fallback_rate = 0

            if total_chats > 0:

                kb_answer_rate = round(

                    (kb_answers / total_chats)
                    * 100,

                    2
                )

                fallback_rate = round(

                    (
                        (soft_fallback +
                         hard_fallback)

                        / total_chats
                    ) * 100,

                    2
                )

            return {

                "total_chats":
                    total_chats,

                "kb_answers":
                    kb_answers,

                "lead_collection":
                    lead_collection,

                "soft_fallback":
                    soft_fallback,

                "hard_fallback":
                    hard_fallback,

                "kb_answer_rate":
                    kb_answer_rate,

                "fallback_rate":
                    fallback_rate
            }

        finally:

            db.close()

    @staticmethod
    def get_conversion_statistics():

        db = SessionLocal()

        try:

            total_leads = db.query(
                Lead
            ).count()

            new = db.query(
                Lead
            ).filter(
                Lead.status == "new"
            ).count()

            contacted = db.query(
                Lead
            ).filter(
                Lead.status == "contacted"
            ).count()

            interested = db.query(
                Lead
            ).filter(
                Lead.status == "interested"
            ).count()

            follow_up = db.query(
                Lead
            ).filter(
                Lead.status == "follow_up"
            ).count()

            admitted = db.query(
                Lead
            ).filter(
                Lead.status == "admitted"
            ).count()

            closed = db.query(
                Lead
            ).filter(
                Lead.status == "closed"
            ).count()

            conversion_rate = 0

            if total_leads > 0:

                conversion_rate = round(

                    (admitted / total_leads)
                    * 100,

                    2
                )

            return {

                "total_leads":
                    total_leads,

                "new":
                    new,

                "contacted":
                    contacted,

                "interested":
                    interested,

                "follow_up":
                    follow_up,

                "admitted":
                    admitted,

                "closed":
                    closed,

                "conversion_rate":
                    conversion_rate
            }

        finally:

            db.close()

    @staticmethod
    def get_rag_statistics():

        db = SessionLocal()

        try:

            total_chats = db.query(
                ChatHistory
            ).count()

            kb_answers = db.query(
                ChatHistory
            ).filter(
                ChatHistory.response_type ==
                "kb_answer"
            ).count()

            rag_answers = db.query(
                ChatHistory
            ).filter(
                ChatHistory.response_type ==
                "rag_answer"
            ).count()

            lead_collection = db.query(
                ChatHistory
            ).filter(
                ChatHistory.response_type ==
                "lead_collection"
            ).count()

            soft_fallback = db.query(
                ChatHistory
            ).filter(
                ChatHistory.response_type ==
                "soft_fallback"
            ).count()

            hard_fallback = db.query(
                ChatHistory
            ).filter(
                ChatHistory.response_type ==
                "hard_fallback"
            ).count()

            rag_usage_percentage = 0
            kb_usage_percentage = 0
            escalation_percentage = 0

            if total_chats > 0:

                rag_usage_percentage = round(

                    (rag_answers / total_chats)
                    * 100,

                    2
                )

                kb_usage_percentage = round(

                    (kb_answers / total_chats)
                    * 100,

                    2
                )

                escalation_percentage = round(

                    (
                        (
                            lead_collection +
                            soft_fallback +
                            hard_fallback
                        )
                        / total_chats
                    ) * 100,

                    2
                )

            return {

                "total_chats":
                    total_chats,

                "kb_answers":
                    kb_answers,

                "rag_answers":
                    rag_answers,

                "lead_collection":
                    lead_collection,

                "soft_fallback":
                    soft_fallback,

                "hard_fallback":
                    hard_fallback,

                "kb_usage_percentage":
                    kb_usage_percentage,

                "rag_usage_percentage":
                    rag_usage_percentage,

                "escalation_percentage":
                    escalation_percentage
            }

        finally:

            db.close()
    
    @staticmethod
    def get_recent_leads(limit=10):

        db = SessionLocal()

        try:

            leads = (

                db.query(
                    Lead
                )

                .order_by(
                    Lead.created_at.desc()
                )

                .limit(limit)

                .all()

            )

            return [

                {

                    "lead_id":
                        lead.lead_id,

                    "name":
                        lead.full_name,

                    "phone":
                        lead.phone_number,

                    "qualification":
                        lead.qualification,

                    "career_goal":
                        lead.career_goal,

                    "course":
                        lead.course_interest,

                    "status":
                        lead.status

                }

                for lead in leads

            ]

        finally:

            db.close()