import { useLocation } from "react-router-dom";

import { useAdminAuth } from "../../context/AdminAuthContext";


// ==========================================
// Administrator Page Configuration
// ==========================================

const PAGE_DETAILS = {

    "/admin": {

        title: "Dashboard",

        subtitle: "Student enquiry and chatbot overview"

    },

    "/admin/analytics": {

        title: "Analytics",

        subtitle: "Chatbot performance and conversion insights"

    },

    "/admin/leads": {

        title: "Student Leads",

        subtitle: "Student enquiry and admission management"

    }

};


// ==========================================
// Administrator Avatar Initials
// ==========================================

function getAdminInitials(username) {

    if (!username) {

        return "A";

    }

    const parts = username

        .split(/[_.-]+/)

        .filter(Boolean);

    if (parts.length >= 2) {

        return (

            parts[0][0] +

            parts[1][0]

        ).toUpperCase();

    }

    return username.slice(0, 2).toUpperCase();

}


// ==========================================
// Administrator Dashboard Navbar
// ==========================================

function TopNavbar() {

    const location = useLocation();

    const currentPath = location.pathname.replace(/\/+$/, "");

    const pageDetails = PAGE_DETAILS[currentPath] || {

        title: "Administration",

        subtitle: "DOT-NET AI Administration"

    };


    const {

        admin,

        isAuthenticated,

        isChecking,

        isSubmitting,

        logout

    } = useAdminAuth();


    const isBusy = isChecking || isSubmitting;


    // ==========================================
    // Secure Administrator Logout
    // ==========================================

    async function handleLogout() {

        if (!isAuthenticated || isBusy) {

            return;

        }

        await logout();

    }


    // ==========================================
    // Responsive Navbar Interface
    // ==========================================

    return (

        <header
            className="
                flex
                min-w-0
                flex-col
                justify-between
                gap-4
                rounded-xl
                bg-white
                p-4
                shadow-md
                sm:p-5
                xl:flex-row
                xl:items-center
            "
        >

            {/* Dynamic Page Heading */}

            <div className="min-w-0">

                <h1
                    className="
                        break-words
                        text-2xl
                        font-bold
                        text-gray-800
                        sm:text-3xl
                    "
                >

                    {pageDetails.title}

                </h1>

                <p className="mt-1 text-sm text-gray-500">

                    {pageDetails.subtitle}

                </p>

            </div>


            {/* Authenticated Administrator */}

            {isAuthenticated && admin && (

                <div
                    className="
                        flex
                        min-w-0
                        flex-wrap
                        items-center
                        gap-3
                        sm:gap-4
                    "
                >

                    {/* Administrator Avatar */}

                    <div
                        aria-hidden="true"
                        className="
                            flex
                            h-10
                            w-10
                            shrink-0
                            items-center
                            justify-center
                            rounded-full
                            bg-[#142c4e]
                            font-semibold
                            text-white
                            sm:h-11
                            sm:w-11
                        "
                    >

                        {getAdminInitials(admin.username)}

                    </div>


                    {/* Administrator Identity */}

                    <div className="min-w-0 flex-1">

                        <p
                            className="
                                break-all
                                text-sm
                                font-semibold
                                text-gray-800
                            "
                        >

                            {admin.username}

                        </p>

                        <p className="text-xs text-gray-500">

                            {admin.role === "admin"

                                ? "Administrator"

                                : "Unknown role"}

                        </p>

                    </div>


                    {/* Secure Logout Button */}

                    <button
                        type="button"
                        onClick={handleLogout}
                        disabled={isBusy}
                        aria-busy={isBusy}
                        className="
                            shrink-0
                            rounded-lg
                            border
                            border-red-200
                            bg-red-50
                            px-4
                            py-2
                            text-sm
                            font-medium
                            text-red-700
                            transition-colors
                            hover:bg-red-100
                            disabled:cursor-not-allowed
                            disabled:opacity-50
                            focus-visible:outline-2
                            focus-visible:outline-offset-2
                            focus-visible:outline-red-600
                        "
                    >

                        {isBusy ? "Please wait..." : "Sign out"}

                    </button>

                </div>

            )}

        </header>

    );

}

export default TopNavbar;