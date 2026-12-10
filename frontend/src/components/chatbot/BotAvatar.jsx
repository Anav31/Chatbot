import ChatIcon from "./ChatIcon";

function BotAvatar() {

    return (

        <div className="
            flex h-9 w-9 shrink-0
            items-center justify-center
            rounded-xl bg-blue-100
            text-blue-700
        ">

            <ChatIcon name="bot" />

        </div>

    );
}

export default BotAvatar;