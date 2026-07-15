import { useEffect, useState } from "react";

import {

    getRecentLeads

} from "../../services/analyticsApi";

function RecentLeadsTable() {

    const [

        leads,

        setLeads

    ] = useState([]);

    useEffect(() => {

        async function loadLeads() {

            try {

                const response =

                    await getRecentLeads();

                setLeads(

                    response.recent_leads

                );

            }

            catch (error) {

                console.error(

                    error

                );

            }

        }

        loadLeads();

    }, []);

    const getStatusBadge = (

        status

    ) => {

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

    };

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

            <div
                className="
                    flex
                    justify-between
                    items-center
                    px-6
                    py-4
                    border-b
                "
            >

                <div>

                    <h2
                        className="
                            text-xl
                            font-semibold
                        "
                    >

                        Recent Student Leads

                    </h2>

                    <p
                        className="
                            text-sm
                            text-gray-500
                        "
                    >

                        Latest enquiries received by the chatbot

                    </p>

                </div>

                <button
                    className="
                        text-blue-600
                        hover:text-blue-800
                        font-medium
                    "
                >

                    View All →

                </button>

            </div>

            <table
                className="
                    w-full
                    text-left
                "
            >

                <thead
                    className="
                        bg-gray-50
                    "
                >

                    <tr>

                        <th className="px-6 py-3">

                            Student

                        </th>

                        <th className="px-6 py-3">

                            Phone

                        </th>

                        <th className="px-6 py-3">

                            Qualification

                        </th>

                        <th className="px-6 py-3">

                            Course

                        </th>

                        <th className="px-6 py-3">

                            Status

                        </th>

                        <th className="px-6 py-3">

                            Date

                        </th>

                    </tr>

                </thead>

                <tbody>

                    {

                        leads.map(

                            (

                                lead

                            ) => (

                                <tr

                                    key={

                                        lead.lead_id

                                    }

                                    className="
                                        border-t
                                        hover:bg-gray-50
                                    "

                                >

                                    <td className="px-6 py-4">

                                        <div>

                                            <p className="font-medium">

                                                {

                                                    lead.full_name

                                                }

                                            </p>

                                            <p
                                                className="
                                                    text-sm
                                                    text-gray-500
                                                "
                                            >

                                                {

                                                    lead.career_goal

                                                }

                                            </p>

                                        </div>

                                    </td>

                                    <td className="px-6 py-4">

                                        {

                                            lead.phone_number

                                        }

                                    </td>

                                    <td className="px-6 py-4">

                                        {

                                            lead.qualification

                                        }

                                    </td>

                                    <td className="px-6 py-4">

                                        {

                                            lead.course_interest

                                        }

                                    </td>

                                    <td className="px-6 py-4">

                                        <span

                                            className={`
                                                px-3
                                                py-1
                                                rounded-full
                                                text-sm
                                                font-medium
                                                ${getStatusBadge(
                                                    lead.status
                                                )}
                                            `}

                                        >

                                            {

                                                lead.status

                                            }

                                        </span>

                                    </td>

                                    <td className="px-6 py-4 text-sm text-gray-500">

                                        {

                                            lead.created_at

                                        }

                                    </td>

                                </tr>

                            )

                        )

                    }

                </tbody>

            </table>

        </div>

    );

}

export default RecentLeadsTable;