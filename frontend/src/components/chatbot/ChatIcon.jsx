function ChatIcon({
    name,
    className = "w-5 h-5"
}) {

    const icons = {

        bot: (
            <>
                <rect x="4" y="7" width="16" height="13" rx="4" />
                <path d="M12 3v4M1 12h3M20 12h3" />
                <path d="M9 12h.01M15 12h.01M9 16h6" />
            </>
        ),

        user: (
            <>
                <circle cx="12" cy="8" r="4" />
                <path d="M4 21v-2a8 8 0 0 1 16 0v2" />
            </>
        ),

        chat: (
            <path d="M21 11.5a9 9 0 0 1-9 9H3l2-5a9 9 0 1 1 16-4z" />
        ),

        send: (
            <>
                <path d="m22 2-7 20-4-9-9-4 20-7z" />
                <path d="M22 2 11 13" />
            </>
        ),

        minimize: (
            <path d="M5 12h14" />
        ),

        close: (
            <path d="m6 6 12 12M18 6 6 18" />
        ),

        plus: (
            <path d="M12 5v14M5 12h14" />
        ),

        arrow: (
            <path d="m9 6 6 6-6 6" />
        ),

        alert: (
            <>
                <circle cx="12" cy="12" r="9" />
                <path d="M12 8v5M12 16h.01" />
            </>
        )
    };

    return (

        <svg
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="1.8"
            strokeLinecap="round"
            strokeLinejoin="round"
            className={className}
            aria-hidden="true"
        >

            {icons[name]}

        </svg>

    );
}

export default ChatIcon;