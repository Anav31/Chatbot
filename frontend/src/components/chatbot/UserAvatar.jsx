import ChatIcon from "./ChatIcon";

function UserAvatar() {

    return (

        <div className="
            flex h-9 w-9 shrink-0
            items-center justify-center
            rounded-xl bg-slate-200
            text-slate-600
        ">

            <ChatIcon name="user" />

        </div>

    );
}

export default UserAvatar;