import ChatWindow from "../components/chatbot/ChatWindow";

function ChatbotPage() {

    return (

        <div
            className="
                h-screen
                bg-slate-100
                overflow-hidden
                flex
                items-center
                justify-center
            "
        >

            <ChatWindow />

        </div>
    );
}

export default ChatbotPage;