import { useEffect, useState } from "react";

import DashboardLayout from "../components/dashboard/DashboardLayout";
import Sidebar from "../components/dashboard/Sidebar";
import TopNavbar from "../components/dashboard/TopNavbar";
import StatCard from "../components/dashboard/StatCard";
import RecentLeadsTable from "../components/dashboard/RecentLeadsTable";

import { getOverview } from "../services/analyticsApi";

import { getAdminApiErrorMessage } from "../services/adminAuthApi";


// ==========================================
// Analytics Response Validation
// ==========================================

function validateOverview(analytics) {

    if (
        !analytics ||
        typeof analytics !== "object" ||
        Array.isArray(analytics)
    ) {

        throw new Error("Invalid dashboard analytics response.");

    }

    const countFields = [

        "total_chats",
        "total_leads",
        "total_escalations",
        "admitted"

    ];

    const validCounts = countFields.every(

        (field) =>

            Number.isSafeInteger(analytics[field]) &&
            analytics[field] >= 0

    );

    const validConversionRate =

        Number.isFinite(analytics.conversion_rate) &&
        analytics.conversion_rate >= 0 &&
        analytics.conversion_rate <= 100;

    if (!validCounts || !validConversionRate) {

        throw new Error("Invalid dashboard analytics values.");

    }

    return {

        total_chats: analytics.total_chats,
        total_leads: analytics.total_leads,
        total_escalations: analytics.total_escalations,
        admitted: analytics.admitted,
        conversion_rate: analytics.conversion_rate

    };

}


// ==========================================
// Administrator Dashboard
// ==========================================

function AdminDashboard() {

    const [overview, setOverview] = useState(null);

    const [isLoading, setIsLoading] = useState(true);

    const [error, setError] = useState("");

    const [retryCount, setRetryCount] = useState(0);


    // ==========================================
    // Retrieve Dashboard Analytics
    // ==========================================

    useEffect(() => {

        const controller = new AbortController();

        async function loadDashboard() {

            try {

                const response = await getOverview(

                    controller.signal

                );

                if (controller.signal.aborted) {

                    return;

                }

                const analytics = validateOverview(

                    response?.analytics

                );

                setOverview(analytics);

                setError("");

            }

            catch (requestError) {

                if (controller.signal.aborted) {

                    return;

                }

                setOverview(null);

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

        void loadDashboard();

        return () => {

            controller.abort();

        };

    }, [retryCount]);


    // ==========================================
    // Retry Dashboard Request
    // ==========================================

    function handleRetry() {

        if (isLoading) {

            return;

        }

        setOverview(null);

        setError("");

        setIsLoading(true);

        setRetryCount((previous) => previous + 1);

    }


    // ==========================================
    // Dashboard Interface
    // ==========================================

    return (

        <DashboardLayout>

            <div className="flex gap-6">

                <Sidebar />

                <div className="flex-1 min-w-0">

                    <TopNavbar />

                    <section
                        id="analytics-overview"
                        aria-label="Dashboard analytics overview"
                        className="scroll-mt-6"
                    >

                    {/* Analytics Loading State */}

                    {isLoading && (

                        <div
                            role="status"
                            aria-live="polite"
                            aria-busy="true"
                            className="
                                mt-6
                                bg-white
                                rounded-xl
                                shadow-sm
                                p-8
                                text-center
                            "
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

                                Loading dashboard analytics...

                            </p>

                        </div>

                    )}


                    {/* Analytics Error State */}

                    {!isLoading && error && (

                        <div
                            role="alert"
                            className="
                                mt-6
                                rounded-xl
                                border
                                border-red-200
                                bg-red-50
                                p-6
                            "
                        >

                            <h2 className="font-semibold text-red-800">

                                Unable to load dashboard analytics

                            </h2>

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


                    {/* Analytics Success State */}

                    {!isLoading && !error && overview && (

                        <div
                            className="
                                grid
                                grid-cols-1
                                sm:grid-cols-2
                                lg:grid-cols-3
                                xl:grid-cols-5
                                gap-6
                                mt-6
                            "
                        >

                            <StatCard

                                title="Total Chats"

                                value={overview.total_chats}

                                icon="💬"

                                color="text-blue-500"

                            />

                            <StatCard

                                title="Total Leads"

                                value={overview.total_leads}

                                icon="👥"

                                color="text-green-500"

                            />

                            <StatCard

                                title="Escalations"

                                value={overview.total_escalations}

                                icon="⚠️"

                                color="text-red-500"

                            />

                            <StatCard

                                title="Admitted"

                                value={overview.admitted}

                                icon="🎓"

                                color="text-purple-500"

                            />

                            <StatCard

                                title="Conversion"

                                value={`${overview.conversion_rate}%`}

                                icon="📈"

                                color="text-orange-500"

                            />

                        </div>

                    )}

                    </section>

                    {/* Independent Recent Leads Section */}

                    <section
                        id="recent-student-leads"
                        aria-label="Recent student leads"
                        className="scroll-mt-6"
                    >

                        <RecentLeadsTable />

                    </section>

                </div>

            </div>

        </DashboardLayout>

    );

}

export default AdminDashboard;