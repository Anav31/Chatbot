import axios from "axios";

export function getApiErrorMessage(error) {

    if (axios.isCancel(error)) {
        return "The request was cancelled.";
    }

    if (
        error.code === "ECONNABORTED" ||
        error.code === "ETIMEDOUT"
    ) {
        return "The assistant is taking longer than expected. Please try again shortly.";
    }

    if (!error.response) {

        if (axios.isAxiosError(error)) {
            return "Unable to connect to the server. Please check your connection and try again.";
        }

        return "An unexpected response was received. Please try again.";
    }

    switch (error.response.status) {

        case 400:
            return "The request could not be processed.";

        case 401:
            return "Your session has expired. Please start a new conversation.";

        case 403:
            return "You do not have permission to perform this action.";

        case 409:
            return "A request is already being processed. Please wait.";

        case 413:
            return "Your message is too large. Please shorten it.";

        case 422:
            return "Please check your message and try again.";

        case 429:
            return "Too many requests. Please wait a moment before trying again.";

        case 503:
            return "The service is temporarily unavailable or busy. Please try again shortly.";

        default:
            return "Something went wrong on the server. Please try again later.";
    }
}