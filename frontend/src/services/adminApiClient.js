
import axios from "axios";

import apiClient from "./apiClient";


// ==========================================
// Administrator API Client
// ==========================================

const adminApiClient = axios.create({

    baseURL: apiClient.defaults.baseURL,

    timeout: Math.min(
        apiClient.defaults.timeout,
        15000
    ),

    withCredentials: true,

    headers: {
        "Content-Type": "application/json"
    }

});


// ==========================================
// Administrator Session Expiration Handling
// ==========================================

export const ADMIN_UNAUTHORIZED_EVENT =
    "admin:unauthorized";


adminApiClient.interceptors.response.use(

    (response) => response,

    (error) => {

        const status = error.response?.status;

        const requestPath = (
            error.config?.url || ""
        ).split("?")[0].replace(/\/+$/, "");

        const isLoginRequest =
            requestPath === "/admin/auth/login";

        if (
            status === 401 &&
            !isLoginRequest &&
            typeof window !== "undefined"
        ) {

            window.dispatchEvent(
                new Event(ADMIN_UNAUTHORIZED_EVENT)
            );

        }

        return Promise.reject(error);

    }

);


export default adminApiClient;
