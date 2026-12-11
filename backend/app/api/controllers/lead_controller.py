from app.database.schemas.lead_schema import (

    LeadCreateRequest,

    LeadStatusUpdateRequest
)

from app.services.leads.lead_service import (
    LeadService
)
from datetime import datetime, timezone, timedelta

from fastapi.responses import StreamingResponse
from fastapi import HTTPException

# ==========================================
# Complete Lead Serialization
# ==========================================

def serialize_lead(lead):

    return {

        "lead_id":
            lead.lead_id,

        "full_name":
            lead.full_name,

        "phone_number":
            lead.phone_number,

        "qualification":
            lead.qualification,

        "course_interest":
            lead.course_interest,

        "career_goal":
            lead.career_goal,

        "status":
            lead.status,

        "created_at": (

            lead.created_at.isoformat()

            if lead.created_at is not None

            else None

        )

    }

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

    if lead is None:

        raise HTTPException(

            status_code=404,

            detail="Lead not found"
        )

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


# ==========================================
# Student Lead Status Update
# ==========================================

def update_lead_status(

    lead_id: int,

    request: LeadStatusUpdateRequest
):

    lead = LeadService.update_lead_status(

        lead_id,

        request.status
    )

    if lead is None:

        raise HTTPException(

            status_code=404,

            detail="Lead not found"
        )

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

# ==========================================
# Paginated Lead Controller
# ==========================================

def get_paginated_leads(
    search=None,
    status=None,
    course=None,
    page=1,
    page_size=20
):

    result = LeadService.get_paginated_leads(

        search=search,

        status=status,

        course=course,

        page=page,

        page_size=page_size

    )

    return {

        "success": True,

        "leads": [

            serialize_lead(lead)

            for lead in result["leads"]

        ],

        "pagination":
            result["pagination"]

    }

# ==========================================
# Student Leads CSV Download
# ==========================================

def export_leads_csv(
    search=None,
    status=None,
    course=None
):

    ist_timezone = timezone(
        timedelta(hours=5, minutes=30)
    )

    current_date = datetime.now(
        ist_timezone
    ).strftime("%Y-%m-%d")

    filename = (
        f"student_leads_{current_date}.csv"
    )

    csv_content = LeadService.generate_leads_csv(

        search=search,

        status=status,

        course=course

    )

    return StreamingResponse(

        csv_content,

        media_type="text/csv",

        headers={

            "Content-Disposition":
                f'attachment; filename="{filename}"',

            "Cache-Control":
                "no-store",

            "Pragma":
                "no-cache",

            "X-Content-Type-Options":
                "nosniff"

        }

    )