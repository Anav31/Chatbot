import { NavLink, Link } from "react-router-dom";


// ==========================================
// Administrator Dashboard Sidebar
// ==========================================

function Sidebar() {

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


    return (

        <aside
            className="
                w-64
                shrink-0
                bg-blue-700
                text-white
                rounded-xl
                p-6
                shadow-lg
            "
        >

            <h2 className="text-2xl font-bold mb-8">

                DOT-NET AI

            </h2>


            {/* Administrator Navigation */}

            <nav aria-label="Administrator navigation">

                <ul className="space-y-2">


                    {/* Dashboard */}

                    <li>

                        <NavLink

                            to="/admin"

                            end

                            className={({ isActive }) =>

                                `${navigationClass} ${
                                    isActive
                                        ? "bg-white/20 font-semibold"
                                        : ""
                                }`

                            }

                        >

                            <span aria-hidden="true">📊</span>

                            Dashboard

                        </NavLink>

                    </li>


                    {/* Analytics Overview */}

                    <li>

                        <a

                            href="#analytics-overview"

                            className={navigationClass}

                        >

                            <span aria-hidden="true">📈</span>

                            Analytics

                        </a>

                    </li>


                    {/* Recent Student Leads */}

                    <li>

                        <a

                            href="#recent-student-leads"

                            className={navigationClass}

                        >

                            <span aria-hidden="true">👥</span>

                            Leads

                        </a>

                    </li>


                    {/* Future Conversations Interface */}

                    <li>

                        <span
                            aria-disabled="true"
                            className="
                                flex
                                items-center
                                gap-3
                                rounded-lg
                                px-3
                                py-3
                                opacity-60
                                cursor-not-allowed
                            "
                        >

                            <span aria-hidden="true">💬</span>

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

            <div className="mt-8 border-t border-white/20 pt-5">

                <Link

                    to="/"

                    className={navigationClass}

                >

                    <span aria-hidden="true">🏠</span>

                    Return to website

                </Link>

            </div>

        </aside>

    );

}

export default Sidebar;