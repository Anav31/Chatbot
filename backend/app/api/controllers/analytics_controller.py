from app.services.analytics.analytics_service import (
    AnalyticsService
)


def get_analytics_overview():

    return {

        "success": True,

        "analytics":
            AnalyticsService.get_overview()
    }

def get_course_analytics():

    return {

        "success": True,

        "course_analytics":

            AnalyticsService
            .get_course_statistics()
    }

def get_escalation_analytics():

    return {

        "success": True,

        "escalation_analytics":

            AnalyticsService
            .get_escalation_statistics()
    }

def get_chat_analytics():

    return {

        "success": True,

        "chat_analytics":

            AnalyticsService
            .get_chat_statistics()
    }

def get_conversion_analytics():

    return {

        "success": True,

        "conversion_analytics":

            AnalyticsService
            .get_conversion_statistics()
    }

def get_rag_statistics():

    return {

        "success": True,

        "rag_analytics":

            AnalyticsService
            .get_rag_statistics()
    }

def get_recent_leads():

    return {

        "success": True,

        "recent_leads":

            AnalyticsService.get_recent_leads()

    }