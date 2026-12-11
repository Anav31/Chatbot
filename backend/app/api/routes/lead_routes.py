from fastapi import APIRouter, Depends, Path, Query

from typing import Annotated, Literal

from app.core.security.admin_auth import require_admin

from app.api.controllers.lead_controller import (
    create_lead,
    get_all_leads,
    get_lead_by_id,
    update_lead_status,
    get_dashboard_metrics,
    get_paginated_leads,
    export_leads_csv
)

from app.database.schemas.lead_schema import (
    LeadCreateRequest,
    LeadStatusUpdateRequest
)

# ==========================================
# Supported Lead Status Filters
# ==========================================

LeadStatusFilter = Literal[

    "new",

    "contacted",

    "interested",

    "follow_up",

    "admitted",

    "closed"

]

router = APIRouter(
    prefix="/leads",
    tags=["Leads"]
)


@router.post("/")
def add_lead(request: LeadCreateRequest):
    return create_lead(request)


@router.get(
    "/",
    dependencies=[Depends(require_admin)]
)
def fetch_leads():
    return get_all_leads()

# ==========================================
# Paginated Student Leads
# ==========================================

@router.get(
    "/paginated",
    dependencies=[Depends(require_admin)]
)
def fetch_paginated_leads(

    search: Annotated[
        str | None,
        Query(max_length=100)
    ] = None,

    status: Annotated[
        LeadStatusFilter | None,
        Query()
    ] = None,

    course: Annotated[
        str | None,
        Query(max_length=150)
    ] = None,

    page: Annotated[
        int,
        Query(ge=1, le=100000)
    ] = 1,

    page_size: Annotated[
        int,
        Query(ge=1, le=100)
    ] = 20

):

    return get_paginated_leads(

        search=search,

        status=status,

        course=course,

        page=page,

        page_size=page_size

    )

# ==========================================
# Secure Student Leads CSV Export
# ==========================================

@router.get(
    "/export/csv",
    dependencies=[Depends(require_admin)]
)
def download_leads_csv(

    search: Annotated[
        str | None,
        Query(max_length=100)
    ] = None,

    status: Annotated[
        LeadStatusFilter | None,
        Query()
    ] = None,

    course: Annotated[
        str | None,
        Query(max_length=150)
    ] = None

):

    return export_leads_csv(

        search=search,

        status=status,

        course=course

    )

@router.get(
    "/dashboard/metrics",
    dependencies=[Depends(require_admin)]
)
def dashboard_metrics():
    return get_dashboard_metrics()


@router.get(
    "/{lead_id}",
    dependencies=[Depends(require_admin)]
)
def fetch_lead(
    lead_id: Annotated[int, Path(gt=0)]
):
    return get_lead_by_id(lead_id)

@router.put(
    "/{lead_id}",
    dependencies=[Depends(require_admin)]
)
def change_lead_status(
    lead_id: Annotated[int, Path(gt=0)],
    request: LeadStatusUpdateRequest
):
    return update_lead_status(
        lead_id,
        request
    )