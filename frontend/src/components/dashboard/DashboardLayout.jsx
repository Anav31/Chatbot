// ==========================================
// Responsive Administrator Dashboard Layout
// ==========================================

function DashboardLayout({

    children

}) {

    return (

        <div
            className="
                min-h-screen
                min-w-0
                bg-slate-100
                p-3
                sm:p-4
                lg:p-6
            "
        >

            {children}

        </div>

    );

}

export default DashboardLayout;