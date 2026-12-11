import { useAdminAuth } from "../../context/AdminAuthContext";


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
    // Navbar Interface
    // ==========================================

    return (

        <div
            className="
                bg-white
                rounded-xl
                shadow-md
                p-5
                flex
                flex-col
                sm:flex-row
                justify-between
                sm:items-center
                gap-4
            "
        >

            {/* Dashboard Heading */}

            <div>

                <h1 className="text-3xl font-bold">

                    Dashboard

                </h1>

                <p className="text-gray-500">

                    DOT-NET AI Analytics

                </p>

            </div>


            {/* Authenticated Administrator */}

            {isAuthenticated && admin && (

                <div
                    className="
                        flex
                        flex-wrap
                        items-center
                        gap-4
                    "
                >

                    {/* Administrator Avatar */}

                    <div
                        aria-hidden="true"
                        className="
                            h-11
                            w-11
                            shrink-0
                            rounded-full
                            bg-[#142c4e]
                            text-white
                            flex
                            items-center
                            justify-center
                            font-semibold
                        "
                    >

                        {getAdminInitials(admin.username)}

                    </div>


                    {/* Administrator Identity */}

                    <div className="min-w-0">

                        <p
                            className="
                                text-sm
                                font-semibold
                                text-gray-800
                                break-all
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
                            rounded-lg
                            border
                            border-red-200
                            bg-red-50
                            px-4
                            py-2
                            text-sm
                            font-medium
                            text-red-700
                            hover:bg-red-100
                            transition-colors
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

        </div>

    );

}

export default TopNavbar;