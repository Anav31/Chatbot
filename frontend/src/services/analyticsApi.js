import adminApiClient from "./adminApiClient";

// ==========================================
// Administrator Analytics API Service
// ==========================================

// ==========================================
// Dashboard Overview
// ==========================================

export const getOverview = async (signal) => {

    const response = await adminApiClient.get(

        "/analytics/overview",

        {
            signal
        }

    );

    return response.data;

};

// ==========================================
// Course Analytics
// ==========================================

export const getCourseStats = async (signal) => {

    const response = await adminApiClient.get(

        "/analytics/course-stats",

        {
            signal
        }

    );

    return response.data;

};

// ==========================================
// Escalation Analytics
// ==========================================

export const getEscalationStats = async (signal) => {

    const response = await adminApiClient.get(

        "/analytics/escalation-stats",

        {
            signal
        }

    );

    return response.data;

};

// ==========================================
// Chat Analytics
// ==========================================

export const getChatStats = async (signal) => {

    const response = await adminApiClient.get(

        "/analytics/chat-stats",

        {
            signal
        }

    );

    return response.data;

};

// ==========================================
// Conversion Analytics
// ==========================================

export const getConversionStats = async (signal) => {

    const response = await adminApiClient.get(

        "/analytics/conversion-stats",

        {
            signal
        }

    );

    return response.data;

};

// ==========================================
// RAG Performance Analytics
// ==========================================

export const getRagStats = async (signal) => {

    const response = await adminApiClient.get(

        "/analytics/rag-statistics",

        {
            signal
        }

    );

    return response.data;

};

// ==========================================
// Recent Student Leads
// ==========================================

export const getRecentLeads = async (signal) => {

    const response = await adminApiClient.get(

        "/analytics/recent-leads",

        {
            signal
        }

    );

    return response.data;

};