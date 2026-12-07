import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;

export const createSession = async () => {

    const response = await axios.post(
        `${API_BASE_URL}/chat/session`
    );

    return response.data.session_id;
};

export const sendMessage = async (
    sessionId,
    message
) => {

    const response = await axios.post(
        `${API_BASE_URL}/chat/`,
        {
            session_id: sessionId,
            message: message
        }
    );

    return response.data;
};