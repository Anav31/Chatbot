import axios from "axios";

const API = axios.create({

    baseURL: import.meta.env.VITE_API_BASE_URL

});

export const getOverview = async () => {

    const response = await API.get(
        "/analytics/overview"
    );

    return response.data;
};

export const getCourseStats = async () => {

    const response = await API.get(
        "/analytics/course-stats"
    );

    return response.data;
};

export const getEscalationStats = async () => {

    const response = await API.get(
        "/analytics/escalation-stats"
    );

    return response.data;
};

export const getChatStats = async () => {

    const response = await API.get(
        "/analytics/chat-stats"
    );

    return response.data;
};

export const getConversionStats = async () => {

    const response = await API.get(
        "/analytics/conversion-stats"
    );

    return response.data;
};

export const getRagStats = async () => {

    const response = await API.get(
        "/analytics/rag-statistics"
    );

    return response.data;
};

export const getRecentLeads = async () => {

    const response = await API.get(

        "/analytics/recent-leads"

    );

    return response.data;

};