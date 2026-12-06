from app.database.database import SessionLocal
from app.database.models.lead_model import Lead
from app.database.schemas.lead_schema import InternalLeadCreateRequest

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

    @staticmethod
    def update_lead_status(

        lead_id: int,

        status: str
    ):

        db = SessionLocal()

        try:

            lead = db.query(
                Lead
            ).filter(
                Lead.lead_id == lead_id
            ).first()

            if not lead:

                return None

            lead.status = status

            db.commit()

            db.refresh(
                lead
            )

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