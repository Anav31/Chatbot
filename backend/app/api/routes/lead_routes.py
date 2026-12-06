from fastapi import APIRouter, Depends, Path
from typing import Annotated

from app.core.security.admin_auth import require_admin

from app.api.controllers.lead_controller import (
    create_lead,
    get_all_leads,
    get_lead_by_id,
    update_lead_status,
    get_dashboard_metrics
)

from app.database.schemas.lead_schema import (
    LeadCreateRequest,
    LeadStatusUpdateRequest
)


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