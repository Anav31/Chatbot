import { useEffect, useState } from "react";

import { getRecentLeads } from "../../services/analyticsApi";

import {
    getAdminApiErrorMessage
} from "../../services/adminAuthApi";
import LeadExportButton from "./LeadExportButton";

// ==========================================
// Recent Leads Response Validation
// ==========================================

function validateRecentLeads(recentLeads) {

    if (!Array.isArray(recentLeads)) {

        throw new Error("Invalid recent leads response.");

    }

    const seenIds = new Set();

    return recentLeads.map((lead) => {

        if (
            !lead ||
            typeof lead !== "object" ||
            Array.isArray(lead)
        ) {

            throw new Error("Invalid student lead record.");

        }

        const validId =

            (
                typeof lead.lead_id === "string" &&
                lead.lead_id.trim().length > 0
            ) ||

            (
                Number.isSafeInteger(lead.lead_id) &&
                lead.lead_id >= 0
            );

        if (!validId) {

            throw new Error("Invalid student lead identifier.");

        }

        const identifier = String(lead.lead_id);

        if (seenIds.has(identifier)) {

            throw new Error("Duplicate student lead identifier.");

        }

        seenIds.add(identifier);

        const textFields = [

            "full_name",
            "phone_number",
            "qualification",
            "course_interest",
            "career_goal",
            "status",
            "created_at"

        ];

        const validFields = textFields.every(

            (field) =>

                lead[field] == null ||
                typeof lead[field] === "string"

        );

        if (!validFields) {

            throw new Error("Invalid student lead information.");

        }

        return {

            lead_id: lead.lead_id,

            full_name: lead.full_name?.trim() ?? "",

            phone_number: lead.phone_number?.trim() ?? "",

            qualification: lead.qualification?.trim() ?? "",

            course_interest: lead.course_interest?.trim() ?? "",

            career_goal: lead.career_goal?.trim() ?? "",

            status: lead.status?.trim() ?? "",

            created_at: lead.created_at?.trim() ?? ""

        };
    });

}


// ==========================================
// Lead Status Badge
// ==========================================

function getStatusBadge(status) {

    switch (status) {

        case "new":

            return "bg-blue-100 text-blue-700";

        case "contacted":

            return "bg-yellow-100 text-yellow-700";

        case "interested":

            return "bg-green-100 text-green-700";

        case "follow_up":

            return "bg-purple-100 text-purple-700";

        case "admitted":

            return "bg-emerald-100 text-emerald-700";

        case "closed":

            return "bg-red-100 text-red-700";

        default:

            return "bg-gray-100 text-gray-700";

    }

}

// ==========================================
// Lead Display Formatting
// ==========================================

function getStatusLabel(status) {

    switch (status) {

        case "new":
            return "New";

        case "contacted":
            return "Contacted";

        case "interested":
            return "Interested";

        case "follow_up":
            return "Follow-up";

        case "admitted":
            return "Admitted";

        case "closed":
            return "Closed";

        default:
            return "Unknown";

    }

}


function formatLeadDate(value) {

    if (!value) {

        return "—";

    }

    const date = new Date(value);

    if (Number.isNaN(date.getTime())) {

        return "—";

    }

    return new Intl.DateTimeFormat("en-IN", {

        day: "2-digit",

        month: "short",

        year: "numeric",

        hour: "2-digit",

        minute: "2-digit",

        hour12: true

    }).format(date);

}

// ==========================================
// Recent Student Leads Component
// ==========================================

function RecentLeadsTable() {

    const [leads, setLeads] = useState([]);

    const [isLoading, setIsLoading] = useState(true);

    const [error, setError] = useState("");

    const [retryCount, setRetryCount] = useState(0);


    // ==========================================
    // Retrieve Recent Student Leads
    // ==========================================

    useEffect(() => {

        const controller = new AbortController();

        async function loadLeads() {

            try {

                const response = await getRecentLeads(

                    controller.signal

                );

                if (controller.signal.aborted) {

                    return;

                }

                const recentLeads = validateRecentLeads(

                    response?.recent_leads

                );

                setLeads(recentLeads);

                setError("");

            }

            catch (requestError) {

                if (controller.signal.aborted) {

                    return;

                }

                setLeads([]);

                setError(

                    getAdminApiErrorMessage(requestError)

                );

            }

            finally {

                if (!controller.signal.aborted) {

                    setIsLoading(false);

                }

            }

        }

        void loadLeads();

        return () => {

            controller.abort();

        };

    }, [retryCount]);


    // ==========================================
    // Retry Recent Leads Request
    // ==========================================

    function handleRetry() {

        if (isLoading) {

            return;

        }

        setLeads([]);

        setError("");

        setIsLoading(true);

        setRetryCount((previous) => previous + 1);

    }


    // ==========================================
    // Recent Student Leads Interface
    // ==========================================

    return (

        <div
            className="
                bg-white
                rounded-xl
                shadow-md
                mt-8
                overflow-hidden
            "
        >

            {/* Section Header */}

            <div className="flex flex-wrap items-center justify-between
                gap-4 border-b border-gray-200 p-5">

                <div>

                    <h2 className="text-lg font-semibold text-gray-800">

                        Recent Student Leads

                    </h2>

                    <p className="mt-1 text-sm text-gray-500">

                        Latest student enquiries collected by the chatbot.

                    </p>

                </div>

                <LeadExportButton label="Download All Leads CSV" />

            </div>

            {/* Loading State */}

            {isLoading && (

                <div
                    role="status"
                    aria-live="polite"
                    aria-busy="true"
                    className="p-8 text-center"
                >

                    <div
                        className="
                            mx-auto
                            mb-4
                            h-8
                            w-8
                            animate-spin
                            rounded-full
                            border-4
                            border-gray-200
                            border-t-blue-600
                        "
                        aria-hidden="true"
                    />

                    <p className="text-gray-600">

                        Loading recent student leads...

                    </p>

                </div>

            )}


            {/* Error State */}

            {!isLoading && error && (

                <div
                    role="alert"
                    className="m-6 rounded-lg bg-red-50 p-5"
                >

                    <h3 className="font-semibold text-red-800">

                        Unable to load recent student leads

                    </h3>

                    <p className="mt-2 text-sm text-red-700">

                        {error}

                    </p>

                    <button
                        type="button"
                        onClick={handleRetry}
                        className="
                            mt-4
                            rounded-lg
                            bg-red-700
                            px-4
                            py-2
                            text-sm
                            font-medium
                            text-white
                            hover:bg-red-800
                        "
                    >

                        Retry

                    </button>

                </div>

            )}


            {/* Empty State */}

            {!isLoading && !error && leads.length === 0 && (

                <div
                    role="status"
                    className="p-10 text-center"
                >

                    <p className="font-medium text-gray-700">

                        No student leads available

                    </p>

                    <p className="mt-2 text-sm text-gray-500">

                        New enquiries will appear here when

                        students submit their information

                        through the chatbot.

                    </p>

                </div>

            )}


            {/* Success State */}

            {!isLoading && !error && leads.length > 0 && (

                <div className="w-full min-w-0 overflow-x-auto">

                    <table
                        aria-label="Recent student leads"
                        className="w-full min-w-[720px] text-left"
                    >

                        <thead className="bg-gray-50">

                            <tr>

                                <th scope="col" className="px-6 py-3">

                                    Student

                                </th>

                                <th scope="col" className="px-6 py-3">

                                    Phone

                                </th>

                                <th scope="col" className="px-6 py-3">

                                    Qualification

                                </th>

                                <th scope="col" className="px-6 py-3">

                                    Course

                                </th>

                                <th scope="col" className="px-6 py-3">

                                    Status

                                </th>

                                <th scope="col" className="px-6 py-3">

                                    Created At

                                </th>

                            </tr>

                        </thead>

                        <tbody>

                            {leads.map((lead) => (

                                <tr
                                    key={lead.lead_id}
                                    className="border-t hover:bg-gray-50"
                                >

                                    <td className="px-6 py-4">

                                        <div>

                                            <p className="font-medium">

                                                {lead.full_name || "—"}

                                            </p>

                                            <p className="text-sm text-gray-500">

                                                {lead.career_goal || "—"}

                                            </p>

                                        </div>

                                    </td>

                                    <td className="px-6 py-4 whitespace-nowrap">

                                        {lead.phone_number || "—"}

                                    </td>

                                    <td className="px-6 py-4">

                                        {lead.qualification || "—"}

                                    </td>

                                    <td className="px-6 py-4">

                                        {lead.course_interest || "—"}

                                    </td>

                                    <td className="px-6 py-4">

                                        <span
                                            className={`
                                                px-3
                                                py-1
                                                rounded-full
                                                text-sm
                                                font-medium
                                                whitespace-nowrap
                                                ${getStatusBadge(lead.status)}
                                            `}
                                        >

                                            {getStatusLabel(lead.status)}

                                        </span>

                                    </td>

                                    <td className="px-6 py-4 text-sm text-gray-500">

                                        {formatLeadDate(lead.created_at)}

                                    </td>

                                </tr>

                            ))}

                        </tbody>

                    </table>

                </div>

            )}

        </div>

    );

}

export default RecentLeadsTable;