import {
    BrowserRouter,
    Routes,
    Route,
    Link,
    Outlet
} from "react-router-dom";


// ==========================================
// Public Pages
// ==========================================

import HomePage from "./pages/HomePage";
import ChatbotPage from "./pages/ChatbotPage";


// ==========================================
// Administrator Pages
// ==========================================

import AdminLoginPage from "./pages/AdminLoginPage";
import AdminDashboard from "./pages/AdminDashboard";
import AdminAnalyticsPage from "./pages/AdminAnalyticsPage";

// ==========================================
// Administrator Authentication
// ==========================================

import ProtectedAdminRoute from
    "./components/auth/ProtectedAdminRoute";

import {
    AdminAuthProvider
} from "./context/AdminAuthContext";
import AdminLeadsPage from "./pages/AdminLeadsPage";

// ==========================================
// Not Found Page
// ==========================================

function NotFoundPage() {

    return (

        <main className="
            min-h-screen flex flex-col
            items-center justify-center
            bg-slate-50 px-6 text-center
        ">

            <p className="
                text-6xl font-bold text-blue-600
            ">
                404
            </p>

            <h1 className="
                mt-4 text-2xl font-bold text-slate-900
            ">
                Page not found
            </h1>

            <p className="mt-3 text-slate-600">
                The page you requested does not exist.
            </p>

            <Link
                to="/"
                className="
                    mt-6 rounded-xl bg-slate-900
                    px-6 py-3 text-white
                    hover:bg-blue-700
                "
            >
                Return to homepage
            </Link>

        </main>

    );

}


// ==========================================
// Administrator Authentication Layout
// ==========================================

function AdminAuthLayout() {

    return (

        <AdminAuthProvider>

            <Outlet />

        </AdminAuthProvider>

    );

}


// ==========================================
// Application Routing
// ==========================================

function App() {

    return (

        <BrowserRouter>

            <Routes>

                {/* Public Website */}

                <Route
                    path="/"
                    element={<HomePage />}
                />


                {/* Public Chatbot */}

                <Route
                    path="/chat"
                    element={<ChatbotPage />}
                />


                {/* Administrator Routes */}

                <Route
                    path="/admin"
                    element={<AdminAuthLayout />}
                >

                    {/* Administrator Login */}

                    <Route
                        path="login"
                        element={<AdminLoginPage />}
                    />


                    {/* Protected Administrator Routes */}

                    <Route element={<ProtectedAdminRoute />}>

                        <Route index element={<AdminDashboard />} />

                        <Route path="analytics" element={<AdminAnalyticsPage />} />

                        <Route path="leads" element={<AdminLeadsPage />} />

                </Route>
                </Route>

                {/* Invalid Routes */}

                <Route
                    path="*"
                    element={<NotFoundPage />}
                />

            </Routes>

        </BrowserRouter>

    );

}


export default App;