from fastapi import APIRouter, Depends

from app.core.security.admin_auth import require_admin

from app.api.controllers.analytics_controller import (
    get_analytics_overview,
    get_course_analytics,
    get_escalation_analytics,
    get_chat_analytics,
    get_conversion_analytics,
    get_rag_statistics,
    get_recent_leads
)


router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"],
    dependencies=[Depends(require_admin)]
)


@router.get("/overview")
def overview():
    return get_analytics_overview()


@router.get("/course-stats")
def course_stats():
    return get_course_analytics()


@router.get("/escalation-stats")
def escalation_stats():
    return get_escalation_analytics()


@router.get("/chat-stats")
def chat_stats():
    return get_chat_analytics()


@router.get("/conversion-stats")
def conversion_stats():
    return get_conversion_analytics()


@router.get("/rag-statistics")
def rag_statistics():
    return get_rag_statistics()


@router.get("/recent-leads")
def recent_leads():
    return get_recent_leads()