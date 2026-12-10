import { Link } from "react-router-dom";

import ChatWindow from "../components/chatbot/ChatWindow";
import ChatHeader from "../components/chatbot/ChatHeader";

function ChatbotPage() {

    return (

        <main className="
            flex h-dvh flex-col
            overflow-hidden bg-slate-100
        ">

            <header className="
                shrink-0 border-b
                border-slate-200
                bg-white px-5 py-3
            ">

                <div className="
                    mx-auto flex max-w-5xl
                    items-center justify-between
                    gap-4
                ">

                    <Link

                        to="/"

                        className="
                            font-bold tracking-tight
                            text-slate-900
                        "
                    >

                        DOT-NET Institute

                    </Link>

                    <Link

                        to="/"

                        className="
                            rounded-lg border
                            border-slate-200
                            px-4 py-2 text-xs
                            font-medium
                            text-slate-700
                            hover:bg-slate-100
                        "
                    >

                        Back to home

                    </Link>

                </div>

            </header>

            <section className="
                mx-auto flex w-full
                max-w-4xl flex-1
                min-h-0 sm:p-5
            ">

                <div className="
                    flex min-h-0 w-full
                    flex-col overflow-hidden
                    bg-white sm:rounded-2xl
                    sm:border sm:border-slate-200
                    sm:shadow-lg
                ">

                    <ChatHeader />

                    <div className="
                        flex-1 min-h-0
                        overflow-hidden
                    ">

                        <ChatWindow />

                    </div>

                </div>

            </section>

        </main>

    );
}

export default ChatbotPage;