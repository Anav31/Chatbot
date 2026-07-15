import { useState } from "react";
import ChatWindow from "./ChatWindow";

function ChatWidget() {

    const [isOpen, setIsOpen] = useState(false);

    return (

        <>

            {/* Floating Button */}

            {
                !isOpen && (

                    <button

                        onClick={() => setIsOpen(true)}

                        className="
                            fixed
                            bottom-6
                            right-6
                            w-16
                            h-16
                            rounded-full
                            bg-blue-600
                            hover:bg-blue-700
                            text-white
                            text-3xl
                            shadow-2xl
                            transition-all
                            duration-300
                            hover:scale-110
                            z-50
                        "

                    >

                        💬

                    </button>

                )
            }

            {/* Chat Window */}

            {

                isOpen && (

                    <div

                        className="
                            fixed
                            bottom-6
                            right-6
                            w-[380px]
                            h-[650px]
                            bg-white
                            rounded-2xl
                            shadow-2xl
                            overflow-hidden
                            z-50
                            flex
                            flex-col
                        "

                    >
                        <div
                            className="
                                flex
                                items-center
                                justify-between
                                bg-blue-600
                                text-white
                                px-4
                                py-3
                            "
                        >

                            <div>

                                <div className="font-semibold">

                                    DOT-NET AI Assistant

                                </div>

                                <div className="text-xs opacity-80">

                                    🟢 Online

                                </div>

                            </div>

                            <button

                                onClick={() => setIsOpen(false)}

                                className="
                                    text-2xl
                                    hover:text-red-200
                                "

                            >

                                ✕

                            </button>

                        </div>

                        <div
                            className="
                                flex-1
                                min-h-0
                                overflow-hidden
                            "
                        >
                            <ChatWindow />
                        </div>

                    </div>

                )

            }

        </>

    );

}

export default ChatWidget;