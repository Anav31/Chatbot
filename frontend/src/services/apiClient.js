import axios from "axios";

const baseURL = (
    import.meta.env.VITE_API_BASE_URL || ""
).trim().replace(/\/+$/, "");

const timeout = Number(
    import.meta.env.VITE_API_TIMEOUT || 90000
);

if (!baseURL) {
    throw new Error("API base URL is not configured.");
}

if (!Number.isFinite(timeout) || timeout <= 0) {
    throw new Error("Invalid API timeout configuration.");
}

const apiClient = axios.create({
    baseURL,
    timeout,
    headers: {
        "Content-Type": "application/json"
    }
});

export default apiClient;