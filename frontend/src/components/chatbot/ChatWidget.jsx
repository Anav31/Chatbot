import {
    useState,
    useRef,
    useEffect
} from "react";

import ChatWindow from "./ChatWindow";
import ChatHeader from "./ChatHeader";
import ChatIcon from "./ChatIcon";

function ChatWidget() {

    const [isOpen, setIsOpen] = useState(false);

    const launcherRef = useRef(null);
    const panelRef = useRef(null);

    const hasOpened = useRef(false);


    useEffect(() => {

        if (isOpen) {

            hasOpened.current = true;

            panelRef.current?.focus();

        } else if (hasOpened.current) {

            launcherRef.current?.focus();
        }

    }, [isOpen]);


    return (

        <>

            {/* Floating Launcher */}

            {!isOpen && (

                <button

                    ref={launcherRef}

                    type="button"

                    onClick={() => setIsOpen(true)}

                    aria-label="Open AI assistant"

                    aria-expanded={false}

                    aria-controls="dotnet-chat-panel"

                    className="
                        fixed bottom-5 right-5 z-50
                        flex items-center gap-3
                        rounded-full bg-blue-600
                        p-4 text-white
                        shadow-xl shadow-blue-900/20
                        transition-colors
                        hover:bg-blue-700
                        sm:px-5
                    "
                >

                    <ChatIcon
                        name="chat"
                        className="h-6 w-6"
                    />

                    <span className="
                        hidden text-sm font-semibold
                        sm:inline
                    ">

                        Ask AI

                    </span>

                </button>

            )}


            {/* Persistent Chat Panel */}

            <section

                id="dotnet-chat-panel"

                ref={panelRef}

                tabIndex={-1}

                aria-label="DOT-NET AI Assistant"

                onKeyDown={(event) => {

                    if (event.key === "Escape") {
                        setIsOpen(false);
                    }
                }}

                className={`
                    fixed inset-0 z-50
                    h-dvh w-full
                    flex-col overflow-hidden
                    bg-white shadow-2xl

                    sm:inset-auto
                    sm:bottom-6 sm:right-6
                    sm:h-[min(680px,calc(100dvh-48px))]
                    sm:w-[420px]
                    sm:max-w-[calc(100vw-48px)]
                    sm:rounded-2xl
                    sm:border sm:border-slate-200

                    ${isOpen ? "flex" : "hidden"}
                `}
            >

                <ChatHeader

                    onMinimize={() =>
                        setIsOpen(false)
                    }

                />

                <div className="
                    flex-1 min-h-0
                    overflow-hidden
                ">

                    <ChatWindow />

                </div>

            </section>

        </>

    );
}

export default ChatWidget;