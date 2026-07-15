import BotAvatar from "./BotAvatar";
import UserAvatar from "./UserAvatar";

function MessageBubble({

    message,

    sender,

    timestamp

}) {

    const isUser =
        sender === "user";

    return (

        <div
            className={`

                flex
                gap-3
                mb-2

                ${
                    isUser
                        ? "justify-end"
                        : "justify-start"
                }
            `}
        >

            {
                !isUser &&

                <BotAvatar />
            }

            <div>

                <div
                    className={`

                        max-w-[80%]
                        rounded-xl
                        px-4
                        py-3
                        shadow-md

                        ${
                            isUser

                            ? "bg-blue-600 text-white"

                            : "bg-white text-gray-800"
                        }
                    `}
                >

                    {message}

                </div>

                <div
                    className={`

                        text-xs
                        mt-1

                        ${
                            isUser

                            ? "text-right text-gray-400"

                            : "text-left text-gray-400"
                        }
                    `}
                >

                    {timestamp}

                </div>

            </div>

            {
                isUser &&

                <UserAvatar />
            }

        </div>
    );
}

export default MessageBubble;