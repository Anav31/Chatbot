import {
    useState,
    useRef
} from "react";

function ChatInput({

    onSend
}) {

    const [message, setMessage] =
        useState("");

    const inputRef =
        useRef(null);

    const handleSend = () => {

        if (
            !message.trim()
        ) return;

        onSend(message);

        setMessage("");

        inputRef
            .current
            ?.focus();
    };

    return (

        <div>

            <div className="flex gap-2">

                <textarea

                    ref={inputRef}

                    value={message}

                    onChange={(e) =>
                        setMessage(
                            e.target.value
                        )
                    }

                    onKeyDown={(e) => {

                        if (

                            e.key === "Enter"

                            &&

                            !e.shiftKey
                        ) {

                            e.preventDefault();

                            handleSend();
                        }
                    }}

                    placeholder="Type your message..."

                    rows={2}

                    className="
                        flex-1
                        border
                        rounded-lg
                        px-4
                        py-2
                        resize-none
                        focus:outline-none
                        focus:ring-2
                        focus:ring-blue-500
                    "
                />

                <button

                    onClick={handleSend}

                    className="
                        bg-blue-600
                        text-white
                        px-5
                        rounded-lg
                        hover:bg-blue-700
                        transition
                    "
                >

                    Send

                </button>

            </div>

            <div
                className="
                    text-xs
                    text-gray-400
                    mt-2
                "
            >

                Press Enter to send • Shift + Enter for new line

            </div>

        </div>
    );
}

export default ChatInput;