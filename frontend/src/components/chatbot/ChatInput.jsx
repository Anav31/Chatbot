import { useState, useRef } from "react";

import ChatIcon from "./ChatIcon";

import {
    MAX_MESSAGE_LENGTH
} from "../../services/chatApi";

import {
    chatbotConfig
} from "../../config/chatbotConfig";

function ChatInput({
    onSend,
    disabled = false
}) {

    const [message, setMessage] = useState("");

    const inputRef = useRef(null);

    const handleSend = () => {

        if (disabled || !message.trim()) return;

        const accepted = onSend(message.trim());

        if (accepted) {

            setMessage("");

            inputRef.current?.focus();
        }
    };

    return (

        <div className="space-y-2">

            <div className="
                flex items-end gap-2
                rounded-xl border
                border-slate-200 bg-slate-50
                p-2 focus-within:border-blue-400
                focus-within:ring-2
                focus-within:ring-blue-100
            ">

                <textarea

                    ref={inputRef}

                    value={message}

                    maxLength={MAX_MESSAGE_LENGTH}

                    aria-label="Your message"

                    onChange={(event) =>
                        setMessage(event.target.value)
                    }

                    onKeyDown={(event) => {

                        if (
                            event.key === "Enter" &&
                            !event.shiftKey &&
                            !event.nativeEvent.isComposing
                        ) {

                            event.preventDefault();

                            handleSend();
                        }
                    }}

                    placeholder="Ask your question..."

                    rows={2}

                    className="
                        min-w-0 flex-1 resize-none
                        bg-transparent px-2 py-2
                        text-sm text-slate-800
                        placeholder:text-slate-400
                        focus:outline-none
                    "
                />

                <button

                    type="button"

                    onClick={handleSend}

                    disabled={
                        disabled || !message.trim()
                    }

                    aria-label="Send message"

                    className="
                        flex h-11 w-11 shrink-0
                        items-center justify-center
                        rounded-xl bg-blue-600
                        text-white transition-colors
                        hover:bg-blue-700
                        disabled:cursor-not-allowed
                        disabled:opacity-40
                    "
                >

                    <ChatIcon name="send" />

                </button>

            </div>

            <div className="
                flex justify-between
                gap-2 text-[10px]
                text-slate-500
            ">

                <span>Enter to send</span>

                <span>
                    {message.length}/{MAX_MESSAGE_LENGTH}
                </span>

            </div>

            <p className="
                text-center text-[10px]
                leading-relaxed text-slate-500
            ">

                {chatbotConfig.disclaimer}

            </p>

        </div>

    );
}

export default ChatInput;