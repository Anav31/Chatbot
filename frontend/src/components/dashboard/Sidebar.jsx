import { useState } from "react";

import { NavLink, Link } from "react-router-dom";


// ==========================================
// Administrator Navigation Configuration
// ==========================================

const NAVIGATION_ITEMS = [

    {
        path: "/admin",
        label: "Dashboard",
        icon: "📊",
        end: true
    },

    {
        path: "/admin/analytics",
        label: "Analytics",
        icon: "📊",
        end: false
    },

    {
        path: "/admin/leads",
        label: "Student Leads",
        icon: "👥",
        end: false
    }

];


// ==========================================
// Administrator Dashboard Sidebar
// ==========================================

function Sidebar() {

    const [isMenuOpen, setIsMenuOpen] = useState(false);


    const navigationClass = `
        flex
        items-center
        gap-3
        rounded-lg
        px-3
        py-3
        transition-colors
        hover:bg-white/15
        focus-visible:outline-2
        focus-visible:outline-offset-2
        focus-visible:outline-white
    `;


    // ==========================================
    // Mobile Navigation Management
    // ==========================================

    function closeMenu() {

        setIsMenuOpen(false);

    }


    return (

        <aside
            className="
                w-full
                shrink-0
                rounded-xl
                bg-blue-700
                p-4
                text-white
                shadow-lg
                lg:w-64
                lg:p-6
            "
        >

            {/* Sidebar Header */}

            <div
                className="
                    flex
                    items-center
                    justify-between
                    gap-4
                    lg:mb-8
                "
            >

                <h2 className="text-xl font-bold lg:text-2xl">

                    DOT-NET AI

                </h2>


                {/* Mobile Navigation Toggle */}

                <button
                    type="button"
                    onClick={() =>
                        setIsMenuOpen((previous) => !previous)
                    }
                    aria-expanded={isMenuOpen}
                    aria-controls="admin-sidebar-navigation"
                    aria-label={
                        isMenuOpen
                            ? "Close administrator navigation"
                            : "Open administrator navigation"
                    }
                    className="
                        flex
                        h-10
                        w-10
                        shrink-0
                        items-center
                        justify-center
                        rounded-lg
                        border
                        border-white/30
                        hover:bg-white/15
                        focus-visible:outline-2
                        focus-visible:outline-offset-2
                        focus-visible:outline-white
                        lg:hidden
                    "
                >

                    {isMenuOpen ? (

                        <svg
                            aria-hidden="true"
                            viewBox="0 0 24 24"
                            fill="none"
                            stroke="currentColor"
                            strokeWidth="2"
                            className="h-6 w-6"
                        >

                            <path
                                strokeLinecap="round"
                                d="M6 6l12 12M18 6L6 18"
                            />

                        </svg>

                    ) : (

                        <svg
                            aria-hidden="true"
                            viewBox="0 0 24 24"
                            fill="none"
                            stroke="currentColor"
                            strokeWidth="2"
                            className="h-6 w-6"
                        >

                            <path
                                strokeLinecap="round"
                                d="M4 6h16M4 12h16M4 18h16"
                            />

                        </svg>

                    )}

                </button>

            </div>


            {/* Responsive Navigation Content */}

            <div
                id="admin-sidebar-navigation"
                className={`
                    ${isMenuOpen ? "block" : "hidden"}
                    mt-4
                    lg:mt-0
                    lg:block
                `}
            >

                <nav aria-label="Administrator navigation">

                    <ul className="space-y-2">

                        {NAVIGATION_ITEMS.map((item) => (

                            <li key={item.path}>

                                <NavLink
                                    to={item.path}
                                    end={item.end}
                                    onClick={closeMenu}
                                    className={({ isActive }) =>
                                        `${navigationClass} ${
                                            isActive
                                                ? "bg-white/20 font-semibold"
                                                : ""
                                        }`
                                    }
                                >

                                    <span aria-hidden="true">

                                        {item.icon}

                                    </span>

                                    <span>

                                        {item.label}

                                    </span>

                                </NavLink>

                            </li>

                        ))}


                        {/* Future Conversations Interface */}

                        <li>

                            <span
                                aria-disabled="true"
                                className="
                                    flex
                                    cursor-not-allowed
                                    items-center
                                    gap-3
                                    rounded-lg
                                    px-3
                                    py-3
                                    opacity-60
                                "
                            >

                                <span aria-hidden="true">

                                    💬

                                </span>

                                <span>

                                    Conversations

                                    <span className="block text-xs">

                                        Coming soon

                                    </span>

                                </span>

                            </span>

                        </li>

                    </ul>

                </nav>


                {/* Public Website Navigation */}

                <div className="mt-6 border-t border-white/20 pt-5">

                    <Link
                        to="/"
                        onClick={closeMenu}
                        className={navigationClass}
                    >

                        <span aria-hidden="true">

                            🏠

                        </span>

                        <span>

                            Return to website

                        </span>

                    </Link>

                </div>

            </div>

        </aside>

    );

}

export default Sidebar;