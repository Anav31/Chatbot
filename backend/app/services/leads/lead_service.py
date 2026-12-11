from app.database.database import SessionLocal
from app.database.models.lead_model import Lead
from app.database.schemas.lead_schema import (
    InternalLeadCreateRequest,
    LeadStatusUpdateRequest
)
import csv
import io

from sqlalchemy import or_

# ==========================================
# CSV Export Security
# ==========================================

def sanitize_csv_value(value):

    if value is None:
        return ""

    text = str(value)

    normalized = text.lstrip(
        " \t\r\n\ufeff"
    )

    if (
        text.startswith(("\t", "\r", "\n"))
        or normalized.startswith(
            ("=", "+", "-", "@", "＝", "＋", "－", "＠")
        )
    ):
        return "'" + text

    return text
class LeadService:

    @staticmethod
    def create_lead(
        full_name: str,
        phone_number: str,
        course_interest: str,
        qualification=None,
        career_goal=None
    ):
        validated = InternalLeadCreateRequest(
            full_name=full_name,
            phone_number=phone_number,
            course_interest=course_interest,
            qualification=qualification,
            career_goal=career_goal
        )

        db = SessionLocal()

        try:

            lead = Lead(
                **validated.model_dump()
            )

            db.add(lead)

            db.commit()

            db.refresh(lead)

            return lead

        except Exception:

            db.rollback()

            raise

        finally:

            db.close()

    # ==========================================
    # Shared Lead Filtering
    # ==========================================

    @staticmethod
    def build_filtered_query(
        db,
        search=None,
        status=None,
        course=None
    ):

        query = db.query(Lead)

        if search and search.strip():

            search = search.strip()

            escaped_search = (
                search
                .replace("\\", "\\\\")
                .replace("%", "\\%")
                .replace("_", "\\_")
            )

            search_pattern = f"%{escaped_search}%"

            query = query.filter(

                or_(

                    Lead.full_name.ilike(
                        search_pattern,
                        escape="\\"
                    ),

                    Lead.phone_number.ilike(
                        search_pattern,
                        escape="\\"
                    )

                )

            )

        if status:

            query = query.filter(
                Lead.status == status
            )

        if course and course.strip():

            escaped_course = (
                course.strip()
                .replace("\\", "\\\\")
                .replace("%", "\\%")
                .replace("_", "\\_")
            )

            query = query.filter(

                Lead.course_interest.ilike(
                    escaped_course,
                    escape="\\"
                )

            )

        return query

    # ==========================================
    # Paginated Lead Retrieval
    # ==========================================

    @staticmethod
    def get_paginated_leads(
        search=None,
        status=None,
        course=None,
        page=1,
        page_size=20
    ):

        db = SessionLocal()

        try:

            query = LeadService.build_filtered_query(
                db=db,
                search=search,
                status=status,
                course=course
            )

            total_records = query.count()

            total_pages = (
                total_records + page_size - 1
            ) // page_size

            leads = (

                query.order_by(

                    Lead.created_at.desc(),

                    Lead.lead_id.desc()

                )

                .offset(
                    (page - 1) * page_size
                )

                .limit(page_size)

                .all()

            )

            return {

                "leads": leads,

                "pagination": {

                    "page": page,

                    "page_size": page_size,

                    "total_records": total_records,

                    "total_pages": total_pages

                }

            }

        finally:

            db.close()

    # ==========================================
    # Student Leads CSV Export
    # ==========================================

    @staticmethod
    def generate_leads_csv(
        search=None,
        status=None,
        course=None
    ):

        db = SessionLocal()

        try:

            query = LeadService.build_filtered_query(
                db=db,
                search=search,
                status=status,
                course=course
            )

            query = query.order_by(

                Lead.created_at.desc(),

                Lead.lead_id.desc()

            )

            buffer = io.StringIO(newline="")

            writer = csv.writer(
                buffer,
                quoting=csv.QUOTE_ALL
            )

            # UTF-8 BOM for Excel compatibility

            yield "\ufeff"

            writer.writerow([

                "Lead ID",

                "Student Name",

                "Phone Number",

                "Qualification",

                "Course Interest",

                "Career Goal",

                "Status",

                "Created At (IST)"

            ])

            yield buffer.getvalue()

            buffer.seek(0)
            buffer.truncate(0)

            status_labels = {

                "new": "New",

                "contacted": "Contacted",

                "interested": "Interested",

                "follow_up": "Follow-up",

                "admitted": "Admitted",

                "closed": "Closed"

            }

            for lead in query.yield_per(500):

                created_at = (

                    lead.created_at.strftime(
                        "%d %b %Y %I:%M %p"
                    )

                    if lead.created_at is not None

                    else ""

                )

                status_label = status_labels.get(
                    lead.status,
                    lead.status
                )

                writer.writerow([

                    sanitize_csv_value(
                        lead.lead_id
                    ),

                    sanitize_csv_value(
                        lead.full_name
                    ),

                    sanitize_csv_value(
                        lead.phone_number
                    ),

                    sanitize_csv_value(
                        lead.qualification
                    ),

                    sanitize_csv_value(
                        lead.course_interest
                    ),

                    sanitize_csv_value(
                        lead.career_goal
                    ),

                    sanitize_csv_value(
                        status_label
                    ),

                    sanitize_csv_value(
                        created_at
                    )

                ])

                yield buffer.getvalue()

                buffer.seek(0)
                buffer.truncate(0)

        finally:

            db.close()

    @staticmethod
    def get_all_leads():

        db = SessionLocal()

        try:

            leads = db.query(
                Lead
            ).all()

            return leads

        finally:

            db.close()
    
    @staticmethod
    def get_lead_by_id(
        lead_id: int
    ):

        db = SessionLocal()

        try:

            return db.query(
                Lead
            ).filter(
                Lead.lead_id == lead_id
            ).first()

        finally:

            db.close()

    # ==========================================
    # Student Lead Status Management
    # ==========================================

    @staticmethod
    def update_lead_status(

        lead_id: int,

        status: str
    ):

        validated = LeadStatusUpdateRequest(
            status=status
        )

        db = SessionLocal()

        try:

            lead = db.query(
                Lead
            ).filter(
                Lead.lead_id == lead_id
            ).first()

            if lead is None:

                return None

            # Avoid unnecessary database writes
            # when the requested status is unchanged.

            if lead.status == validated.status:

                return lead

            lead.status = validated.status

            db.commit()

            db.refresh(lead)

            return lead

        except Exception:

            db.rollback()

            raise

        finally:

            db.close()

    @staticmethod
    def get_dashboard_metrics():

        db = SessionLocal()

        try:

            total_leads = db.query(
                Lead
            ).count()

            new_leads = db.query(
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

                    (admitted / total_leads) * 100,

                    2
                )

            return {

                "total_leads":
                    total_leads,

                "new_leads":
                    new_leads,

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