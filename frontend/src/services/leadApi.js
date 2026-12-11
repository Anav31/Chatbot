import adminApiClient from "./adminApiClient";
import {
    validateLeadStatusUpdate,
    validateLeadStatusResponse
} from "../utils/leadValidation";

// ==========================================
// Shared Lead Filter Parameters
// ==========================================

function buildFilterParams(filters = {}) {

    const params = {};

    if (filters.search?.trim()) {
        params.search = filters.search.trim();
    }

    if (filters.status) {
        params.status = filters.status;
    }

    if (filters.course?.trim()) {
        params.course = filters.course.trim();
    }

    return params;

}


// ==========================================
// Paginated Student Leads
// ==========================================

export async function getPaginatedLeads(
    filters = {},
    page = 1,
    pageSize = 20,
    signal
) {

    const response = await adminApiClient.get(
        "/leads/paginated",
        {
            params: {
                ...buildFilterParams(filters),
                page,
                page_size: pageSize
            },
            signal
        }
    );

    return response.data;

}


// ==========================================
// CSV Filename Generation
// ==========================================

function getCsvFilename() {

    const date = new Intl.DateTimeFormat("en-CA", {
        timeZone: "Asia/Kolkata",
        year: "numeric",
        month: "2-digit",
        day: "2-digit"
    }).formatToParts(new Date());

    const parts = Object.fromEntries(
        date.map(({ type, value }) => [type, value])
    );

    return `student_leads_${parts.year}-${parts.month}-${parts.day}.csv`;

}


// ==========================================
// Secure Student Leads CSV Download
// ==========================================

export async function downloadLeadsCsv(
    filters = {},
    signal
) {

    const response = await adminApiClient.get(
        "/leads/export/csv",
        {
            params: buildFilterParams(filters),

            responseType: "blob",

            timeout: 120000,

            signal
        }
    );

    const contentType = String(
        response.headers["content-type"] || ""
    ).split(";")[0].trim().toLowerCase();

    if (
        contentType !== "text/csv" ||
        !(response.data instanceof Blob) ||
        response.data.size === 0
    ) {
        throw new Error("Invalid CSV download response.");
    }

    if (signal?.aborted) {
        return false;
    }

    const objectUrl = URL.createObjectURL(response.data);

    const link = document.createElement("a");

    try {

        link.href = objectUrl;

        link.download = getCsvFilename();

        document.body.appendChild(link);

        link.click();

        return true;

    } finally {

        link.remove();

        window.setTimeout(() => {
            URL.revokeObjectURL(objectUrl);
        }, 1000);

    }

}

// ==========================================
// Secure Student Lead Status Update
// ==========================================

export async function updateLeadStatus(
    leadId,
    status,
    signal
) {

    const validated = validateLeadStatusUpdate(
        leadId,
        status
    );

    const response = await adminApiClient.put(

        `/leads/${validated.lead_id}`,

        {
            status: validated.status
        },

        {
            signal
        }

    );

    return validateLeadStatusResponse(

        response.data,

        validated.lead_id,

        validated.status

    );

}