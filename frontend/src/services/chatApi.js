import apiClient from "./apiClient";

const SESSION_PATTERN = /^[a-zA-Z0-9_-]{43}$/;

export const MAX_MESSAGE_LENGTH = 2000;

export const createSession = async (signal) => {

    const response = await apiClient.post(
        "/chat/session",
        null,
        { signal }
    );

    const sessionId = response.data?.session_id;

    if (
        typeof sessionId !== "string" ||
        !SESSION_PATTERN.test(sessionId)
    ) {
        throw new Error("Invalid session response.");
    }

    return sessionId;
};

export const sendMessage = async (
    sessionId,
    message,
    signal
) => {

    if (
        typeof sessionId !== "string" ||
        !SESSION_PATTERN.test(sessionId)
    ) {
        throw new Error("Invalid session identifier.");
    }

    if (typeof message !== "string") {
        throw new Error("Invalid message.");
    }

    const cleanMessage = message.trim();

    if (
        !cleanMessage ||
        cleanMessage.length > MAX_MESSAGE_LENGTH
    ) {
        throw new Error("Invalid message length.");
    }

    const response = await apiClient.post(
        "/chat/",
        {
            session_id: sessionId,
            message: cleanMessage
        },
        { signal }
    );

    const data = response.data;

    if (
        !data ||
        typeof data.bot_response !== "string" ||
        !data.bot_response.trim()
    ) {
        throw new Error("Invalid chatbot response.");
    }

    return data;
};