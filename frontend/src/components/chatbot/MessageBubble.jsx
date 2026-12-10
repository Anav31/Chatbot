import BotAvatar from "./BotAvatar";
import UserAvatar from "./UserAvatar";

function MessageBubble({
    sender,
    message,
    timestamp
}) {

    const isUser = sender === "user";

    return (

        <div className={`
            flex items-start gap-2.5
            ${isUser ? "flex-row-reverse" : ""}
        `}>

            {isUser ? <UserAvatar /> : <BotAvatar />}

            <div className={`
                flex min-w-0 max-w-[85%]
                flex-col gap-1
                ${isUser ? "items-end" : "items-start"}
            `}>

                <div className={`
                    min-w-0 max-w-full
                    whitespace-pre-wrap
                    wrap-anywhere
                    rounded-2xl px-4 py-3
                    text-sm leading-relaxed

                    ${isUser
                        ? "rounded-tr-sm bg-blue-600 text-white"
                        : "rounded-tl-sm border border-slate-200 bg-white text-slate-700 shadow-sm"
                    }
                `}>

                    {message}

                </div>

                {timestamp && (

                    <span className="
                        px-1 text-[10px]
                        text-slate-500
                    ">

                        {timestamp}

                    </span>

                )}

            </div>

        </div>

    );
}

export default MessageBubble;