function DashboardLayout({

    children

}) {

    return (

        <div
            className="
                min-h-screen
                bg-slate-100
                p-6
            "
        >

            {children}

        </div>

    );

}

export default DashboardLayout;