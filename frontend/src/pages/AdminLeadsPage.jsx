import { useState } from "react";

import DashboardLayout from "../components/dashboard/DashboardLayout";

import Sidebar from "../components/dashboard/Sidebar";

import TopNavbar from "../components/dashboard/TopNavbar";

import LeadFilters from "../components/dashboard/LeadFilters";

import LeadsTable from "../components/dashboard/LeadsTable";

import LeadPagination from "../components/dashboard/LeadPagination";

import LeadExportButton from "../components/dashboard/LeadExportButton";

import useLeads from "../hooks/useLeads";

import {
    getLeadStatusLabel
} from "../utils/leadValidation";


// ==========================================
// Student Lead Management Page
// ==========================================

export default function AdminLeadsPage() {

    const [statusUpdateMessage, setStatusUpdateMessage] = useState("");

    const {
        leads,
        pagination,
        filters,
        pageSize,
        isLoading,
        error,
        applyFilters,
        resetFilters,
        changePage,
        changePageSize,
        retry
    } = useLeads();

    const hasActiveFilters = Boolean(
        filters.search ||
        filters.status ||
        filters.course
    );


    // ==========================================
    // Successful Lead Status Update
    // ==========================================

    function handleStatusUpdated(result) {

        setStatusUpdateMessage(

            `Lead #${result.lead_id} status successfully updated to ` +
            `${getLeadStatusLabel(result.status)}.`

        );

        retry();

    }


    return (

        <DashboardLayout>

            <div className="flex gap-6">

                <Sidebar />

                <div className="min-w-0 flex-1">

                    <TopNavbar />

                    {/* Page Header */}

                    <div className="my-6 flex flex-wrap
                        items-start justify-between gap-4">

                        <div>

                            <h1 className="text-2xl font-bold
                                text-gray-800">

                                Student Lead Management

                            </h1>

                            <p className="mt-1 text-sm text-gray-500">

                                View, search, filter, update and export student
                                enquiries collected by the chatbot.

                            </p>

                        </div>

                        <LeadExportButton
                            label="Download All Leads"
                        />

                    </div>

                    {/* Lead Status Update Notification */}

                    {statusUpdateMessage && (

                        <div
                            role="status"
                            className="mb-6 flex flex-wrap items-center
                            justify-between gap-3 rounded-xl border
                            border-emerald-200 bg-emerald-50 p-4
                            text-sm text-emerald-800"
                        >

                            <span>

                                {statusUpdateMessage}

                            </span>

                            <button
                                type="button"
                                onClick={() => setStatusUpdateMessage("")}
                                aria-label="Dismiss status update notification"
                                className="rounded-md px-2 py-1 font-medium
                                text-emerald-700 hover:bg-emerald-100"
                            >

                                Dismiss

                            </button>

                        </div>

                    )}

                    {/* Lead Filters */}

                    <LeadFilters
                        filters={filters}
                        onApply={applyFilters}
                        onReset={resetFilters}
                        isLoading={isLoading}
                    />

                    {/* Student Lead Records */}

                    <section
                        className="mt-6 overflow-hidden rounded-xl
                        bg-white shadow-md"
                        aria-label="Student lead records"
                        aria-busy={isLoading}
                    >

                        <div className="flex flex-wrap items-center
                            justify-between gap-4 border-b
                            border-gray-200 p-5">

                            <div>

                                <h2 className="text-lg font-semibold
                                    text-gray-800">

                                    Student Leads

                                </h2>

                                <p
                                    className="mt-1 text-sm text-gray-500"
                                    aria-live="polite"
                                >

                                    {pagination
                                        ? `${pagination.total_records
                                            .toLocaleString("en-IN")} ${
                                            hasActiveFilters
                                                ? "matching leads"
                                                : "total leads"
                                        }`
                                        : "Student enquiry records"}

                                </p>

                            </div>

                            <div className="flex flex-wrap gap-3">

                                <button
                                    type="button"
                                    onClick={retry}
                                    disabled={isLoading}
                                    className="self-start rounded-lg
                                    border border-gray-300 px-4 py-2.5
                                    text-sm font-medium text-gray-700
                                    hover:bg-gray-50 disabled:opacity-50"
                                >

                                    Refresh

                                </button>

                                <LeadExportButton
                                    key={JSON.stringify(filters)}
                                    filters={filters}
                                    label="Download Filtered Leads"
                                    disabled={
                                        !hasActiveFilters ||
                                        isLoading ||
                                        Boolean(error) ||
                                        !pagination ||
                                        pagination.total_records === 0
                                    }
                                />

                            </div>

                        </div>

                        {hasActiveFilters && (

                            <div className="border-b border-blue-100
                                bg-blue-50 px-5 py-3 text-sm
                                text-blue-700">

                                Filters are active. Filtered CSV exports
                                include matching leads across all pages.

                            </div>

                        )}

                        {/* Loading State */}

                        {isLoading && (

                            <div
                                role="status"
                                className="flex flex-col items-center
                                justify-center gap-3 py-16"
                            >

                                <div
                                    aria-hidden="true"
                                    className="h-8 w-8 animate-spin
                                    rounded-full border-4 border-blue-100
                                    border-t-blue-600"
                                />

                                <p className="text-sm text-gray-500">

                                    Loading student leads...

                                </p>

                            </div>

                        )}

                        {/* Error State */}

                        {!isLoading && error && (

                            <div
                                role="alert"
                                className="p-8 text-center"
                            >

                                <h3 className="font-semibold text-red-700">

                                    Unable to load student leads

                                </h3>

                                <p className="mt-2 text-sm text-gray-600">

                                    {error}

                                </p>

                                <button
                                    type="button"
                                    onClick={retry}
                                    className="mt-4 rounded-lg
                                    bg-blue-600 px-4 py-2 text-sm
                                    text-white hover:bg-blue-700"
                                >

                                    Retry

                                </button>

                            </div>

                        )}

                        {/* Successful Response */}

                        {!isLoading && !error && (

                            <>

                                <LeadsTable
                                    leads={leads}
                                    onStatusUpdated={handleStatusUpdated}
                                    isLoading={isLoading}
                                />

                                <LeadPagination
                                    pagination={pagination}
                                    pageSize={pageSize}
                                    onPageChange={changePage}
                                    onPageSizeChange={changePageSize}
                                    isLoading={isLoading}
                                    visibleCount={leads.length}
                                />

                            </>

                        )}

                    </section>

                    {/* Data Privacy Notice */}

                    <p className="mt-4 text-xs leading-relaxed
                        text-gray-500">

                        Student lead records contain personal information.
                        Downloaded files should only be shared with
                        authorized staff for legitimate student
                        enquiry follow-up.

                    </p>

                </div>

            </div>

        </DashboardLayout>

    );

}