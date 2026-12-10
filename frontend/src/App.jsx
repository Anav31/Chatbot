import {
    BrowserRouter,
    Routes,
    Route,
    Link
} from "react-router-dom";

import HomePage from "./pages/HomePage";
import ChatbotPage from "./pages/ChatbotPage";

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

function App() {

    return (

        <BrowserRouter>

            <Routes>

                <Route
                    path="/"
                    element={<HomePage />}
                />

                <Route
                    path="/chat"
                    element={<ChatbotPage />}
                />

                <Route
                    path="*"
                    element={<NotFoundPage />}
                />

            </Routes>

        </BrowserRouter>

    );
}

export default App;