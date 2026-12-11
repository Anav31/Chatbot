
import {
    Navigate,
    Outlet
} from "react-router-dom";

import {
    useAdminAuth
} from "../../context/AdminAuthContext";


// ==========================================
// Protected Administrator Route
// ==========================================

export default function ProtectedAdminRoute() {

    const {
        isAuthenticated,
        isChecking,
        isSubmitting
    } = useAdminAuth();


    // ==========================================
    // Authentication Verification Screen
    // ==========================================

    if (isChecking || isSubmitting) {

        return (

            <div className="min-h-screen bg-slate-100 flex items-center justify-center px-4">

                <div
                    role="status"
                    aria-live="polite"
                    aria-busy="true"
                    className="w-full max-w-sm rounded-2xl border border-slate-200 bg-white p-8 text-center shadow-sm"
                >

                    <div
                        aria-hidden="true"
                        className="mx-auto mb-5 h-12 w-12 rounded-full border-4 border-slate-200 border-t-[#142c4e] motion-safe:animate-spin"
                    />

                    <h1 className="text-xl font-semibold text-[#142c4e]">

                        Verifying administrator session

                    </h1>

                    <p className="mt-3 text-sm leading-relaxed text-slate-500">

                        Please wait while your secure
                        administrator session is verified.

                    </p>

                </div>

            </div>

        );

    }


    // ==========================================
    // Unauthorized Administrator Redirect
    // ==========================================

    if (!isAuthenticated) {

        return (

            <Navigate
                to="/admin/login"
                replace
            />

        );

    }


    // ==========================================
    // Authorized Administrator Content
    // ==========================================

    return <Outlet />;

}
