// ==========================================
// Dashboard Components
// ==========================================

import DashboardLayout from
    "../components/dashboard/DashboardLayout";

import Sidebar from
    "../components/dashboard/Sidebar";

import TopNavbar from
    "../components/dashboard/TopNavbar";

import AnalyticsPanel from
    "../components/dashboard/AnalyticsPanel";

import {
    AnalyticsMetric,
    AnalyticsBarChart,
    AnalyticsDonutChart,
    AnalyticsPercentageBar
} from "../components/dashboard/AnalyticsCharts";


// ==========================================
// Analytics API
// ==========================================

import {
    getCourseStats,
    getChatStats,
    getEscalationStats,
    getConversionStats,
    getRagStats
} from "../services/analyticsApi";


// ==========================================
// Analytics Validation
// ==========================================

import {
    validateCourseResponse,
    validateChatResponse,
    validateEscalationResponse,
    validateConversionResponse,
    validateRagResponse
} from "../utils/analyticsValidation";


// ==========================================
// Analytics Hook
// ==========================================

import useAnalytics from "../hooks/useAnalytics";


// ==========================================
// Course Analytics
// ==========================================

function CourseAnalytics() {

    const {
        data,
        isLoading,
        error,
        retry
    } = useAnalytics(
        getCourseStats,
        validateCourseResponse
    );

    const chartData = data
        ? data.map((course) => ({

            name: course.course,

            value: course.lead_count

        })).sort((a, b) => b.value - a.value)
        : [];

    return (

        <AnalyticsPanel
            title="Course Interest"
            description="Student lead distribution across courses."
            isLoading={isLoading}
            error={error}
            onRetry={retry}
            isEmpty={!chartData.length}
        >

            <AnalyticsBarChart
                data={chartData}
                horizontal
                color="#2563eb"
            />

        </AnalyticsPanel>

    );

}


// ==========================================
// Chat Analytics
// ==========================================

function ChatAnalytics() {

    const {
        data,
        isLoading,
        error,
        retry
    } = useAnalytics(
        getChatStats,
        validateChatResponse
    );

    const chartData = data ? [

        {
            name: "KB Answers",
            value: data.kb_answers
        },

        {
            name: "Lead Collection",
            value: data.lead_collection
        },

        {
            name: "Soft Fallback",
            value: data.soft_fallback
        },

        {
            name: "Hard Fallback",
            value: data.hard_fallback
        }

    ] : [];

    return (

        <AnalyticsPanel
            title="Chat Performance"
            description="Chat interaction volume and selected response categories."
            isLoading={isLoading}
            error={error}
            onRetry={retry}
            isEmpty={data?.total_chats === 0}
        >

            {data && (

                <div className="space-y-6">

                    <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 xl:grid-cols-3">

                        <AnalyticsMetric
                            label="Chat Interactions"
                            value={data.total_chats}
                        />

                        <AnalyticsMetric
                            label="KB Answer Rate"
                            value={data.kb_answer_rate}
                            percentage
                        />

                        <AnalyticsMetric
                            label="Fallback Rate"
                            value={data.fallback_rate}
                            percentage
                        />

                    </div>

                    <AnalyticsBarChart
                        data={chartData}
                        horizontal
                        color="#0891b2"
                    />

                    <p className="text-xs text-gray-500">
                        Selected response categories are shown.
                        They may not account for every chat interaction.
                    </p>

                </div>

            )}

        </AnalyticsPanel>

    );

}


// ==========================================
// Escalation Analytics
// ==========================================

function EscalationAnalytics() {

    const {
        data,
        isLoading,
        error,
        retry
    } = useAnalytics(
        getEscalationStats,
        validateEscalationResponse
    );

    const chartData = data ? [

        {
            name: "Lead Collection",
            value: data.lead_collection
        },

        {
            name: "Escalation Intent",
            value: data.escalation_intent
        },

        {
            name: "Soft Fallback",
            value: data.soft_fallback
        },

        {
            name: "Hard Fallback",
            value: data.hard_fallback
        }

    ] : [];

    return (

        <AnalyticsPanel
            title="Escalation Breakdown"
            description="Distribution of configured escalation response categories."
            isLoading={isLoading}
            error={error}
            onRetry={retry}
            isEmpty={data?.total_escalations === 0}
        >

            {data && (

                <div className="space-y-6">

                    <AnalyticsMetric
                        label="Total Escalations"
                        value={data.total_escalations}
                    />

                    <AnalyticsDonutChart
                        data={chartData}
                    />

                </div>

            )}

        </AnalyticsPanel>

    );

}


// ==========================================
// Conversion Analytics
// ==========================================

function ConversionAnalytics() {

    const {
        data,
        isLoading,
        error,
        retry
    } = useAnalytics(
        getConversionStats,
        validateConversionResponse
    );

    const chartData = data ? [

        {
            name: "New",
            value: data.new
        },

        {
            name: "Contacted",
            value: data.contacted
        },

        {
            name: "Interested",
            value: data.interested
        },

        {
            name: "Follow-up",
            value: data.follow_up
        },

        {
            name: "Admitted",
            value: data.admitted
        },

        {
            name: "Closed",
            value: data.closed
        }

    ] : [];

    return (

        <AnalyticsPanel
            title="Lead Conversion"
            description="Current student lead statuses and admission conversion."
            isLoading={isLoading}
            error={error}
            onRetry={retry}
            isEmpty={data?.total_leads === 0}
        >

            {data && (

                <div className="space-y-6">

                    <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 xl:grid-cols-3">

                        <AnalyticsMetric
                            label="Total Leads"
                            value={data.total_leads}
                        />

                        <AnalyticsMetric
                            label="Admissions"
                            value={data.admitted}
                        />

                        <AnalyticsMetric
                            label="Conversion Rate"
                            value={data.conversion_rate}
                            percentage
                        />

                    </div>

                    <AnalyticsBarChart
                        data={chartData}
                        horizontal
                        color="#16a34a"
                    />

                </div>

            )}

        </AnalyticsPanel>

    );

}


// ==========================================
// RAG Analytics
// ==========================================

function RagAnalytics() {

    const {
        data,
        isLoading,
        error,
        retry
    } = useAnalytics(
        getRagStats,
        validateRagResponse
    );

    return (

        <AnalyticsPanel
            title="RAG and Knowledge Base Usage"
            description="Knowledge base, retrieval-augmented and escalation response usage."
            isLoading={isLoading}
            error={error}
            onRetry={retry}
            isEmpty={data?.total_chats === 0}
        >

            {data && (

                <div className="space-y-6">

                    <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 xl:grid-cols-3">

                        <AnalyticsMetric
                            label="Chat Interactions"
                            value={data.total_chats}
                        />

                        <AnalyticsMetric
                            label="KB Answers"
                            value={data.kb_answers}
                        />

                        <AnalyticsMetric
                            label="RAG Answers"
                            value={data.rag_answers}
                        />

                    </div>

                    <div className="space-y-5">

                        <AnalyticsPercentageBar
                            label="Knowledge Base Usage"
                            value={data.kb_usage_percentage}
                            color="#2563eb"
                        />

                        <AnalyticsPercentageBar
                            label="RAG Usage"
                            value={data.rag_usage_percentage}
                            color="#7c3aed"
                        />

                        <AnalyticsPercentageBar
                            label="Escalation Rate"
                            value={data.escalation_percentage}
                            color="#dc2626"
                        />

                    </div>

                    <p className="text-xs text-gray-500">
                        These metrics represent recorded response
                        classifications, not answer accuracy or
                        retrieval quality.
                    </p>

                </div>

            )}

        </AnalyticsPanel>

    );

}


// ==========================================
// Administrator Analytics Page
// ==========================================

function AdminAnalyticsPage() {

    return (

        <DashboardLayout>

            <div className="flex min-w-0 flex-col gap-4 lg:flex-row lg:gap-6">

                <Sidebar />

                <div className="min-w-0 flex-1">

                    <TopNavbar />

                    {/* Page Heading */}

                    <div className="mb-6 mt-6">

                        <h1 className="text-2xl font-bold text-gray-800">
                            Chatbot Analytics
                        </h1>

                        <p className="mt-2 text-sm text-gray-500">
                            Monitor chatbot activity, student engagement,
                            lead conversion and knowledge base usage.
                        </p>

                    </div>


                    {/* Analytics Sections */}

                    <div className="grid grid-cols-1 gap-6 2xl:grid-cols-2">

                        <CourseAnalytics />

                        <ChatAnalytics />

                        <EscalationAnalytics />

                        <ConversionAnalytics />

                        <div className="min-w-0 2xl:col-span-2">

                            <RagAnalytics />

                        </div>

                    </div>

                </div>

            </div>

        </DashboardLayout>

    );

}


export default AdminAnalyticsPage;