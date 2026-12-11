// ==========================================
// Supported Lead Statuses
// ==========================================

export const LEAD_STATUSES = Object.freeze([

    { value: "new", label: "New" },

    { value: "contacted", label: "Contacted" },

    { value: "interested", label: "Interested" },

    { value: "follow_up", label: "Follow-up" },

    { value: "admitted", label: "Admitted" },

    { value: "closed", label: "Closed" }

]);


// ==========================================
// Common Validation Helpers
// ==========================================

function validateObject(value) {

    if (
        !value ||
        typeof value !== "object" ||
        Array.isArray(value)
    ) {
        throw new Error("Invalid student lead response.");
    }

    return value;

}


function validateInteger(value, minimum = 0) {

    if (
        !Number.isSafeInteger(value) ||
        value < minimum
    ) {
        throw new Error("Invalid lead pagination value.");
    }

    return value;

}


function validateText(value) {

    if (value === null || value === undefined) {
        return "";
    }

    if (typeof value !== "string") {
        throw new Error("Invalid student lead field.");
    }

    return value.trim();

}


// ==========================================
// Individual Lead Validation
// ==========================================

function validateLead(lead) {

    validateObject(lead);

    return {

        lead_id: validateInteger(lead.lead_id, 1),

        full_name: validateText(lead.full_name),

        phone_number: validateText(lead.phone_number),

        qualification: validateText(lead.qualification),

        course_interest: validateText(lead.course_interest),

        career_goal: validateText(lead.career_goal),

        status: validateText(lead.status),

        created_at: validateText(lead.created_at)

    };

}


// ==========================================
// Paginated Lead Response Validation
// ==========================================

export function validatePaginatedLeads(response) {

    validateObject(response);

    if (
        response.success !== true ||
        !Array.isArray(response.leads)
    ) {
        throw new Error("Invalid paginated lead response.");
    }

    const pagination = validateObject(
        response.pagination
    );

    const validatedPagination = {

        page: validateInteger(pagination.page, 1),

        page_size: validateInteger(
            pagination.page_size,
            1
        ),

        total_records: validateInteger(
            pagination.total_records
        ),

        total_pages: validateInteger(
            pagination.total_pages
        )

    };

    if (validatedPagination.page_size > 100) {
        throw new Error("Invalid lead page size.");
    }

    const expectedTotalPages = Math.ceil(
        validatedPagination.total_records /
        validatedPagination.page_size
    );

    if (
        validatedPagination.total_pages !== expectedTotalPages
    ) {
        throw new Error("Invalid lead pagination metadata.");
    }

    if (
        response.leads.length >
        validatedPagination.page_size
    ) {
        throw new Error("Lead page size exceeded.");
    }

    const seenIds = new Set();

    const leads = response.leads.map((lead) => {

        const validatedLead = validateLead(lead);

        if (seenIds.has(validatedLead.lead_id)) {
            throw new Error("Duplicate student lead ID.");
        }

        seenIds.add(validatedLead.lead_id);

        return validatedLead;

    });

    return {

        leads,

        pagination: validatedPagination

    };

}


// ==========================================
// Lead Status Display
// ==========================================

export function getLeadStatusLabel(status) {

    return LEAD_STATUSES.find(
        (item) => item.value === status
    )?.label || "Unknown";

}


// ==========================================
// Lead Date Display
// ==========================================

export function formatLeadDate(value) {

    if (!value) {
        return "—";
    }

    // Existing timezone-less timestamps represent IST.

    const hasTimezone = /(?:Z|[+-]\d{2}:\d{2})$/i.test(
        value
    );

    const normalizedValue = hasTimezone
        ? value
        : `${value}+05:30`;

    const date = new Date(normalizedValue);

    if (Number.isNaN(date.getTime())) {
        return "—";
    }

    return new Intl.DateTimeFormat("en-IN", {

        timeZone: "Asia/Kolkata",

        day: "2-digit",

        month: "short",

        year: "numeric",

        hour: "2-digit",

        minute: "2-digit",

        hour12: true

    }).format(date);

}

// ==========================================
// Lead Status Update Validation
// ==========================================

export function validateLeadStatusUpdate(leadId, status) {

    validateInteger(leadId, 1);

    const isValidStatus = LEAD_STATUSES.some(
        (item) => item.value === status
    );

    if (!isValidStatus) {
        throw new Error("Invalid student lead status.");
    }

    return {
        lead_id: leadId,
        status
    };

}


// ==========================================
// Status Update Response Validation
// ==========================================

export function validateLeadStatusResponse(
    response,
    expectedLeadId,
    expectedStatus
) {

    validateObject(response);

    if (response.success !== true) {
        throw new Error("Lead status update was unsuccessful.");
    }

    const validated = validateLeadStatusUpdate(
        response.lead_id,
        response.status
    );

    if (validated.lead_id !== expectedLeadId) {
        throw new Error("Unexpected student lead ID.");
    }

    if (validated.status !== expectedStatus) {
        throw new Error("Unexpected student lead status.");
    }

    return validated;

}