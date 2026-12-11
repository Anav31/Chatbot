
import axios from "axios";

import adminApiClient from "./adminApiClient";


// ==========================================
// Administrator Identity Validation
// ==========================================

function validateAdminIdentity(data) {

    if (
        !data ||
        typeof data !== "object" ||
        typeof data.username !== "string" ||
        !/^[A-Za-z0-9_.-]{3,64}$/.test(
            data.username
        ) ||
        data.role !== "admin"
    ) {

        throw new Error(
            "Invalid administrator identity response."
        );

    }

    return {
        username: data.username,
        role: data.role
    };

}


// ==========================================
// Administrator Login
// ==========================================

export async function loginAdmin(
    username,
    password,
    signal
) {

    const response = await adminApiClient.post(

        "/admin/auth/login",

        {
            username,
            password
        },

        {
            signal
        }

    );

    const data = response.data;

    if (data?.success !== true) {

        throw new Error(
            "Invalid administrator login response."
        );

    }

    return validateAdminIdentity(data.admin);

}


// ==========================================
// Current Administrator Identity
// ==========================================

export async function getCurrentAdmin(signal) {

    const response = await adminApiClient.get(

        "/admin/auth/me",

        {
            signal
        }

    );

    return validateAdminIdentity(
        response.data
    );

}


// ==========================================
// Administrator Logout
// ==========================================

export async function logoutAdmin(signal) {

    const response = await adminApiClient.post(

        "/admin/auth/logout",

        null,

        {
            signal
        }

    );

    if (response.data?.success !== true) {

        throw new Error(
            "Invalid administrator logout response."
        );

    }

    return true;

}


// ==========================================
// Administrator API Error Handling
// ==========================================

export function getAdminApiErrorMessage(
    error,
    operation = "request"
) {

    if (axios.isCancel(error)) {

        return "The request was cancelled.";

    }

    if (
        error?.code === "ECONNABORTED" ||
        error?.code === "ETIMEDOUT"
    ) {

        return "The server is taking longer than expected. Please try again.";

    }

    if (!error?.response) {

        if (axios.isAxiosError(error)) {

            return "Unable to connect to the server. Please check your connection and try again.";

        }

        return "An unexpected response was received. Please try again.";

    }

    switch (error.response.status) {

        case 400:

            return "The request could not be processed.";

        case 401:

            return operation === "login"
                ? "Invalid username or password."
                : "Your administrator session has expired. Please sign in again.";

        case 403:

            return "This administrator request is not permitted.";

        case 413:

            return "The submitted information is too large.";

        case 422:

            return "Please check your username and password and try again.";

        case 429:

            return operation === "login"
                ? "Too many login attempts. Please wait before trying again."
                : "Too many requests. Please wait before trying again.";

        case 503:

            return "The administrator service is temporarily unavailable. Please try again shortly.";

        default:

            return "Something went wrong on the server. Please try again later.";

    }

}
