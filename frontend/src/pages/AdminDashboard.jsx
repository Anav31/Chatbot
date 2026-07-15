import {

    useEffect,

    useState

} from "react";

import DashboardLayout from "../components/dashboard/DashboardLayout";
import Sidebar from "../components/dashboard/Sidebar";
import TopNavbar from "../components/dashboard/TopNavbar";
import StatCard from "../components/dashboard/StatCard";
import RecentLeadsTable from "../components/dashboard/RecentLeadsTable";

import {

    getOverview

} from "../services/analyticsApi";

function AdminDashboard() {

    const [

        overview,

        setOverview

    ] = useState(null);

    useEffect(() => {

        async function loadDashboard() {

            const response =

                await getOverview();

            setOverview(

                response.analytics

            );

        }

        loadDashboard();

    }, []);

    if (!overview)

        return <h2>Loading...</h2>;

    return (

        <DashboardLayout>

            <div
                className="
                    flex
                    gap-6
                "
            >

                <Sidebar />

                <div
                    className="
                        flex-1
                    "
                >

                    <TopNavbar />

                    <div
                        className="
                            grid
                            grid-cols-2
                            lg:grid-cols-5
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

                    <RecentLeadsTable />

                </div>

            </div>

        </DashboardLayout>

    );

}

export default AdminDashboard;