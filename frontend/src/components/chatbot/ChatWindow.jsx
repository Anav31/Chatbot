import { useState, useEffect, useRef } from "react";
import MessageBubble from "./MessageBubble";
import ChatInput from "./ChatInput";
import { sendMessage } from "../../services/chatApi";

function ChatWindow() {
    const [messages, setMessages] =
        useState([
            {
                sender: "bot",

                message:
                    "Hello! I am the DOT-NET AI Assistant. How can I help you today?",

                timestamp:
                    new Date()
                        .toLocaleTimeString(
                            [],
                            {
                                hour: "2-digit",
                                minute: "2-digit"
                            }
                        )
            }
        ]);

    const [isTyping, setIsTyping] = useState(false);
    const messagesEndRef = useRef(null);
    const [sessionId] = useState(crypto.randomUUID());
    useEffect(() => {

        messagesEndRef
            .current
            ?.scrollIntoView({

                behavior:
                    "smooth"
            });

    }, [messages, isTyping]);

    const handleSend =
        async (
            message
        ) => {

            setMessages(
                (prev) => [

                    ...prev,

                    {
                        sender: "user",

                        message,

                        timestamp:
                            new Date()
                                .toLocaleTimeString(
                                    [],
                                    {
                                        hour: "2-digit",
                                        minute: "2-digit"
                                    }
                                )
                    }
                ]
            );
            setIsTyping(true);
            console.log("Session ID:", sessionId);
            console.log("Message:", message);
            try {
                const response = await sendMessage(sessionId, message);
                setIsTyping(false);

                setMessages(
                    (prev) => [

                        ...prev,

                        {
                            sender: "bot",

                            message:
                                response.bot_response,

                            timestamp:
                                new Date()
                                    .toLocaleTimeString(
                                        [],
                                        {
                                            hour: "2-digit",
                                            minute: "2-digit"
                                        }
                                    )
                        }
                    ]
                );

            } catch (error) {

                console.error(
                    error
                );

                setIsTyping(
                    false
                );

                setMessages(
                    (prev) => [

                        ...prev,

                        {
                            sender: "bot",

                            message:
                                "Unable to connect to the server."
                        }
                    ]
                );
            }
        };

        return (

        <div className="h-full flex flex-col min-h-0">

            {/* Messages */}

            <div
                className="
                    flex-1
                    overflow-y-auto
                    p-4
                    space-y-4
                    bg-gray-50
                    chat-scrollbar
                "
            >

                {messages.map(
                    (
                        msg,
                        index
                    ) => (

                        <MessageBubble

                            key={index}

                            sender={msg.sender}

                            message={msg.message}

                            timestamp={msg.timestamp}

                        />

                    )
                )}

                {

                    isTyping && (

                        <div
                            className="
                                flex
                                items-center
                                gap-2
                                text-gray-500
                                ml-2
                            "
                        >

                            <span className="animate-bounce">•</span>

                            <span className="animate-bounce [animation-delay:150ms]">•</span>

                            <span className="animate-bounce [animation-delay:300ms]">•</span>

                            <span className="text-sm">

                                DOT-NET AI is typing...

                            </span>

                        </div>

                    )

                }

                <div ref={messagesEndRef} />

            </div>

            {/* Input */}

            <div
                className="
                    border-t
                    bg-white
                    p-3
                    shrink-0
                "
            >

                <ChatInput

                    onSend={handleSend}

                />

            </div>

        </div>

    );
}

export default ChatWindow;