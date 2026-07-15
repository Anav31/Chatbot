from app.database.schemas.lead_schema import (

    LeadCreateRequest,

    LeadStatusUpdateRequest
)

from app.services.leads.lead_service import (
    LeadService
)


def create_lead(
    request: LeadCreateRequest
):

    lead = LeadService.create_lead(

        request.full_name,

        request.phone_number,

        request.course_interest
    )

    return {

        "success": True,

        "lead_id":
            lead.lead_id,

        "message":
            "Lead created successfully"
    }


def get_all_leads():

    leads = LeadService.get_all_leads()

    return [

        {

            "lead_id":
                lead.lead_id,

            "full_name":
                lead.full_name,

            "phone_number":
                lead.phone_number,

            "course_interest":
                lead.course_interest,

            "created_at":
                lead.created_at,

            "status":
                lead.status
        }

        for lead in leads
    ]


def get_lead_by_id(
    lead_id: int
):

    lead = (
        LeadService
        .get_lead_by_id(
            lead_id
        )
    )

    if not lead:

        return {

            "success": False,

            "message":
                "Lead not found"
        }

    return {

        "success": True,

        "lead_id":
            lead.lead_id,

        "full_name":
            lead.full_name,

        "phone_number":
            lead.phone_number,

        "course_interest":
            lead.course_interest,

        "created_at":
            lead.created_at,

        "status":
            lead.status
    }


def update_lead_status(

    lead_id: int,

    request: LeadStatusUpdateRequest
):

    lead = (
        LeadService
        .update_lead_status(

            lead_id,

            request.status
        )
    )

    if not lead:

        return {

            "success": False,

            "message":
                "Lead not found"
        }

    return {

        "success": True,

        "lead_id":
            lead.lead_id,

        "status":
            lead.status,

        "message":
            "Lead status updated successfully"
    }

def get_dashboard_metrics():

    metrics = (
        LeadService
        .get_dashboard_metrics()
    )

    return {

        "success": True,

        "metrics":
            metrics
    }