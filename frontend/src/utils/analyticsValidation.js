// ==========================================
// Common Analytics Validation
// ==========================================

function validateObject(value) {

    if (!value || typeof value !== "object" || Array.isArray(value)) {
        throw new Error("Invalid analytics response.");
    }

    return value;

}


function validateCount(value, field) {

    if (!Number.isSafeInteger(value) || value < 0) {
        throw new Error(`Invalid analytics count: ${field}`);
    }

    return value;

}


function validatePercentage(value, field) {

    if (!Number.isFinite(value) || value < 0 || value > 100) {
        throw new Error(`Invalid analytics percentage: ${field}`);
    }

    return value;

}


// ==========================================
// Generic Metrics Validation
// ==========================================

export function validateMetrics(data, countFields, percentageFields = []) {

    validateObject(data);

    const result = {};

    for (const field of countFields) {
        result[field] = validateCount(data[field], field);
    }

    for (const field of percentageFields) {
        result[field] = validatePercentage(data[field], field);
    }

    return result;

}


// ==========================================
// Course Analytics Validation
// ==========================================

export function validateCourseAnalytics(data) {

    if (!Array.isArray(data)) {
        throw new Error("Invalid course analytics response.");
    }

    return data.map((item) => {

        validateObject(item);

        if (
            typeof item.course !== "string" ||
            !item.course.trim()
        ) {
            throw new Error("Invalid course name.");
        }

        return {
            course: item.course.trim(),
            lead_count: validateCount(
                item.lead_count,
                "lead_count"
            )
        };

    });

}

// ==========================================
// Endpoint-Specific Analytics Validators
// ==========================================

export function validateCourseResponse(response) {

    return validateCourseAnalytics(
        response.course_analytics
    );

}


export function validateChatResponse(response) {

    return validateMetrics(

        response.chat_analytics,

        [
            "total_chats",
            "kb_answers",
            "lead_collection",
            "soft_fallback",
            "hard_fallback"
        ],

        [
            "kb_answer_rate",
            "fallback_rate"
        ]

    );

}


export function validateEscalationResponse(response) {

    return validateMetrics(

        response.escalation_analytics,

        [
            "lead_collection",
            "escalation_intent",
            "soft_fallback",
            "hard_fallback",
            "total_escalations"
        ]

    );

}


export function validateConversionResponse(response) {

    return validateMetrics(

        response.conversion_analytics,

        [
            "total_leads",
            "new",
            "contacted",
            "interested",
            "follow_up",
            "admitted",
            "closed"
        ],

        [
            "conversion_rate"
        ]

    );

}


export function validateRagResponse(response) {

    return validateMetrics(

        response.rag_analytics,

        [
            "total_chats",
            "kb_answers",
            "rag_answers",
            "lead_collection",
            "soft_fallback",
            "hard_fallback"
        ],

        [
            "kb_usage_percentage",
            "rag_usage_percentage",
            "escalation_percentage"
        ]

    );

}