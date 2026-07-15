import ChatWidget from "./components/chatbot/ChatWidget";

function App() {

    return (

        <div className="min-h-screen bg-slate-100">

            {/* Website Content */}

            <div className="p-10">

                <h1 className="text-5xl font-bold">

                    DOT-NET Institute

                </h1>

                <p className="mt-4 text-gray-600">

                    Website Demo

                </p>

            </div>

            <ChatWidget />

        </div>

    );

}

export default App;