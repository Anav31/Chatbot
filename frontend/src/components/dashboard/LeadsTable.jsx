import {
    formatLeadDate
} from "../../utils/leadValidation";

import LeadStatusEditor from "./LeadStatusEditor";


const HEADERS = [
    "Lead ID",
    "Student Name",
    "Phone Number",
    "Qualification",
    "Course Interest",
    "Career Goal",
    "Status",
    "Created At (IST)"
];


export default function LeadsTable({
    leads,
    onStatusUpdated,
    isLoading = false
}) {

    if (leads.length === 0) {

        return (

            <div className="px-5 py-12 text-center">

                <p className="font-semibold text-gray-700">
                    No student leads found
                </p>

                <p className="mt-2 text-sm text-gray-500">
                    Try changing or resetting your search filters.
                </p>

            </div>

        );

    }

    return (

        <div className="overflow-x-auto">

            <table
                className="w-full text-left text-sm"
                aria-label="Student leads"
            >

                <thead className="bg-gray-50 text-gray-600">

                    <tr>

                        {HEADERS.map((header) => (

                            <th
                                key={header}
                                scope="col"
                                className="whitespace-nowrap px-5 py-4
                                font-semibold"
                            >
                                {header}
                            </th>

                        ))}

                    </tr>

                </thead>

                <tbody className="divide-y divide-gray-100">

                    {leads.map((lead) => (

                        <tr
                            key={lead.lead_id}
                            className="hover:bg-gray-50"
                        >

                            <td className="px-5 py-4 text-gray-500">
                                #{lead.lead_id}
                            </td>

                            <td className="min-w-40 break-words px-5 py-4
                                font-medium text-gray-800">
                                {lead.full_name || "—"}
                            </td>

                            <td className="whitespace-nowrap px-5 py-4">
                                {lead.phone_number || "—"}
                            </td>

                            <td className="min-w-36 break-words px-5 py-4">
                                {lead.qualification || "—"}
                            </td>

                            <td className="min-w-40 break-words px-5 py-4">
                                {lead.course_interest || "—"}
                            </td>

                            <td className="min-w-44 break-words px-5 py-4">
                                {lead.career_goal || "—"}
                            </td>

                            <td className="min-w-48 px-5 py-4 align-top">

                                <LeadStatusEditor
                                    key={`${lead.lead_id}-${lead.status}`}
                                    leadId={lead.lead_id}
                                    currentStatus={lead.status}
                                    onUpdated={onStatusUpdated}
                                    disabled={isLoading}
                                />

                            </td>

                            <td className="whitespace-nowrap px-5 py-4
                                text-gray-600">
                                {formatLeadDate(lead.created_at)}
                            </td>

                        </tr>

                    ))}

                </tbody>

            </table>

        </div>

    );

}