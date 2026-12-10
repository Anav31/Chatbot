import ChatIcon from "./ChatIcon";

import {
    chatbotConfig
} from "../../config/chatbotConfig";

function ChatHeader({ onMinimize }) {

    return (

        <header className="
            flex shrink-0 items-center
            justify-between gap-3
            bg-slate-900 px-4 py-4
            text-white
        ">

            <div className="
                flex min-w-0 items-center gap-3
            ">

                <div className="
                    flex h-11 w-11 shrink-0
                    items-center justify-center
                    rounded-xl bg-blue-600
                ">

                    <ChatIcon
                        name="bot"
                        className="w-6 h-6"
                    />

                </div>

                <div className="min-w-0">

                    <h2 className="
                        truncate text-sm
                        font-semibold sm:text-base
                    ">

                        {chatbotConfig.name}

                    </h2>

                    <p className="
                        truncate text-xs text-slate-400
                    ">

                        {chatbotConfig.subtitle}

                    </p>

                </div>

            </div>

            {onMinimize && (

                <button
                    type="button"
                    onClick={onMinimize}
                    aria-label="Minimize chatbot"
                    className="
                        rounded-lg p-2
                        text-slate-300
                        hover:bg-white/10
                        hover:text-white
                    "
                >

                    <ChatIcon name="minimize" />

                </button>

            )}

        </header>

    );
}

export default ChatHeader;