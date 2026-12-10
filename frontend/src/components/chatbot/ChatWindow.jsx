import {
    useState,
    useEffect,
    useRef
} from "react";

import MessageBubble from "./MessageBubble";
import ChatInput from "./ChatInput";
import ChatIcon from "./ChatIcon";
import BotAvatar from "./BotAvatar";

import {
    chatbotConfig
} from "../../config/chatbotConfig";

import {
    sendMessage,
    createSession,
    MAX_MESSAGE_LENGTH
} from "../../services/chatApi";

import {
    getApiErrorMessage
} from "../../services/apiErrors";


function getTimestamp() {

    return new Date().toLocaleTimeString([], {
        hour: "2-digit",
        minute: "2-digit"
    });
}


function createWelcomeMessage() {

    return {
        sender: "bot",
        message: chatbotConfig.welcomeMessage,
        timestamp: getTimestamp()
    };
}


function ChatWindow() {

    const [messages, setMessages] = useState(
        () => [createWelcomeMessage()]
    );

    const [isTyping, setIsTyping] = useState(false);

    const [errorMessage, setErrorMessage] =
        useState("");

    const [failedMessage, setFailedMessage] =
        useState("");

    const [conversationVersion, setConversationVersion] =
        useState(0);

    const [confirmReset, setConfirmReset] =
        useState(false);

    const messagesEndRef = useRef(null);
    const sessionIdRef = useRef(null);
    const requestInProgress = useRef(false);
    const controllerRef = useRef(null);


    useEffect(() => {

        const reduceMotion = window.matchMedia(
            "(prefers-reduced-motion: reduce)"
        ).matches;

        messagesEndRef.current?.scrollIntoView({
            behavior: reduceMotion ? "auto" : "smooth",
            block: "nearest"
        });

    }, [messages, isTyping, errorMessage]);


    useEffect(() => {

        return () => {
            controllerRef.current?.abort();
        };

    }, []);


    const resetConversation = () => {

        if (requestInProgress.current) return;

        sessionIdRef.current = null;

        setMessages([createWelcomeMessage()]);

        setErrorMessage("");
        setFailedMessage("");
        setConfirmReset(false);

        setConversationVersion(
            (previous) => previous + 1
        );
    };


    const handleSend = (message) => {

        const cleanMessage = message.trim();

        if (
            requestInProgress.current ||
            !cleanMessage ||
            cleanMessage.length > MAX_MESSAGE_LENGTH
        ) {
            return false;
        }

        requestInProgress.current = true;

        const controller = new AbortController();

        controllerRef.current = controller;

        setErrorMessage("");
        setFailedMessage("");
        setConfirmReset(false);
        setIsTyping(true);

        setMessages((previous) => [
            ...previous,
            {
                sender: "user",
                message: cleanMessage,
                timestamp: getTimestamp()
            }
        ]);


        const processRequest = async () => {

            try {

                if (!sessionIdRef.current) {

                    sessionIdRef.current =
                        await createSession(
                            controller.signal
                        );
                }

                const response = await sendMessage(
                    sessionIdRef.current,
                    cleanMessage,
                    controller.signal
                );

                if (controller.signal.aborted) return;

                setMessages((previous) => [
                    ...previous,
                    {
                        sender: "bot",
                        message: response.bot_response,
                        timestamp: getTimestamp()
                    }
                ]);

            } catch (error) {

                if (controller.signal.aborted) return;

                setFailedMessage(cleanMessage);

                if (error.response?.status === 401) {

                    sessionIdRef.current = null;

                    setMessages([
                        createWelcomeMessage()
                    ]);

                    setErrorMessage(
                        "Your session has expired. Start again by sending your message."
                    );

                } else {

                    setErrorMessage(
                        getApiErrorMessage(error)
                    );
                }

            } finally {

                if (
                    controllerRef.current === controller
                ) {

                    controllerRef.current = null;

                    requestInProgress.current = false;

                    if (!controller.signal.aborted) {
                        setIsTyping(false);
                    }
                }
            }
        };

        void processRequest();

        return true;
    };


    return (

        <div className="
            flex h-full min-h-0
            flex-col bg-slate-50
        ">

            {/* Conversation Toolbar */}

            <div className="
                flex shrink-0 items-center
                justify-between gap-2
                border-b border-slate-200
                bg-white px-4 py-2.5
            ">

                <span className="
                    text-xs font-medium
                    text-slate-500
                ">

                    AI-powered guidance

                </span>

                <button

                    type="button"

                    disabled={isTyping}

                    onClick={() =>
                        setConfirmReset(true)
                    }

                    className="
                        inline-flex items-center gap-1
                        rounded-lg px-2 py-1.5
                        text-xs font-semibold
                        text-blue-700
                        hover:bg-blue-50
                        disabled:opacity-40
                    "
                >

                    <ChatIcon
                        name="plus"
                        className="w-4 h-4"
                    />

                    New chat

                </button>

            </div>


            {/* Reset Confirmation */}

            {confirmReset && (

                <div className="
                    shrink-0 border-b
                    border-amber-200
                    bg-amber-50 p-3
                ">

                    <p className="
                        text-xs leading-relaxed
                        text-amber-900
                    ">

                        Start a new conversation?
                        Your current conversation
                        will no longer be visible.

                    </p>

                    <div className="
                        mt-2 flex justify-end gap-2
                    ">

                        <button

                            type="button"

                            onClick={() =>
                                setConfirmReset(false)
                            }

                            className="
                                rounded-lg px-3 py-2
                                text-xs text-slate-600
                                hover:bg-white
                            "
                        >

                            Cancel

                        </button>

                        <button

                            type="button"

                            onClick={resetConversation}

                            className="
                                rounded-lg bg-slate-900
                                px-3 py-2 text-xs
                                font-medium text-white
                            "
                        >

                            Start new chat

                        </button>

                    </div>

                </div>

            )}


            {/* Messages */}

            <div

                role="log"

                aria-label="Conversation messages"

                aria-live="polite"

                className="
                    chat-scrollbar flex-1
                    overflow-y-auto
                    overscroll-contain
                    space-y-5 p-4 sm:p-5
                "
            >

                {messages.map((msg, index) => (

                    <MessageBubble

                        key={index}

                        sender={msg.sender}

                        message={msg.message}

                        timestamp={msg.timestamp}

                    />

                ))}


                {/* Suggested Questions */}

                {messages.length === 1 &&
                    !isTyping &&
                    !errorMessage && (

                    <div className="space-y-2.5">

                        <p className="
                            text-[10px] font-semibold
                            uppercase tracking-wider
                            text-slate-500
                        ">

                            Suggested questions

                        </p>

                        {chatbotConfig.suggestedQuestions.map(
                            (question) => (

                            <button

                                key={question}

                                type="button"

                                onClick={() =>
                                    handleSend(question)
                                }

                                className="
                                    flex w-full
                                    items-center
                                    justify-between gap-3
                                    rounded-xl border
                                    border-blue-100
                                    bg-white px-4 py-3
                                    text-left text-xs
                                    font-medium
                                    text-slate-700
                                    transition-colors
                                    hover:border-blue-300
                                    hover:bg-blue-50
                                "
                            >

                                <span>{question}</span>

                                <ChatIcon
                                    name="arrow"
                                    className="
                                        h-4 w-4 shrink-0
                                        text-blue-600
                                    "
                                />

                            </button>

                        ))}

                    </div>

                )}


                {/* Typing Indicator */}

                {isTyping && (

                    <div className="
                        flex items-start gap-2.5
                    ">

                        <BotAvatar />

                        <div

                            role="status"

                            className="
                                rounded-2xl rounded-tl-sm
                                border border-slate-200
                                bg-white px-4 py-3
                                shadow-sm
                            "
                        >

                            <div className="
                                flex items-center gap-1.5
                            ">

                                {[0, 1, 2].map((index) => (

                                    <span

                                        key={index}

                                        aria-hidden="true"

                                        style={{
                                            animationDelay:
                                                `${index * 150}ms`
                                        }}

                                        className="
                                            h-2 w-2
                                            animate-bounce
                                            rounded-full
                                            bg-blue-500
                                        "
                                    />

                                ))}

                            </div>

                            <p className="
                                mt-2 text-[10px]
                                text-slate-500
                            ">

                                Preparing your response...

                            </p>

                        </div>

                    </div>

                )}


                {/* Error Presentation */}

                {errorMessage && (

                    <div

                        role="alert"

                        className="
                            rounded-xl border
                            border-amber-200
                            bg-amber-50 p-3
                        "
                    >

                        <div className="
                            flex items-start gap-2
                        ">

                            <ChatIcon
                                name="alert"
                                className="
                                    h-5 w-5 shrink-0
                                    text-amber-600
                                "
                            />

                            <p className="
                                text-xs leading-relaxed
                                text-amber-900
                            ">

                                {errorMessage}

                            </p>

                        </div>

                        {failedMessage && (

                            <details className="
                                mt-3 text-xs
                                text-amber-900
                            ">

                                <summary className="
                                    cursor-pointer
                                    font-medium
                                ">

                                    View your last message

                                </summary>

                                <p className="
                                    mt-2 whitespace-pre-wrap
                                    wrap-anywhere
                                    rounded-lg bg-white p-2
                                ">

                                    {failedMessage}

                                </p>

                            </details>

                        )}

                    </div>

                )}

                <div ref={messagesEndRef} />

            </div>


            {/* Input Area */}

            <div className="
                shrink-0 border-t
                border-slate-200
                bg-white p-3
            ">

                <ChatInput

                    key={conversationVersion}

                    onSend={handleSend}

                    disabled={isTyping}

                />

            </div>

        </div>

    );
}

export default ChatWindow;