function Sidebar() {

    return (

        <div
            className="
                w-64
                bg-blue-700
                text-white
                rounded-xl
                p-6
                shadow-lg
            "
        >

            <h2
                className="
                    text-2xl
                    font-bold
                    mb-8
                "
            >

                DOT-NET AI

            </h2>

            <ul
                className="
                    space-y-5
                "
            >

                <li>📊 Dashboard</li>

                <li>📈 Analytics</li>

                <li>👥 Leads</li>

                <li>💬 Conversations</li>

            </ul>

        </div>

    );

}

export default Sidebar;