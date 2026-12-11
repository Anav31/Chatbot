import { Link } from "react-router-dom";
import ChatWidget from "../components/chatbot/ChatWidget";

const guidanceCategories = [
    {
        number: "01",
        title: "Explore Courses",
        description:
            "Discover available programs and find a learning path aligned with your interests.",
        icon: "book"
    },
    {
        number: "02",
        title: "Career Guidance",
        description:
            "Understand career opportunities and identify skills relevant to your professional goals.",
        icon: "career"
    },
    {
        number: "03",
        title: "Admission Support",
        description:
            "Get assistance with admission-related questions and connect with a counselor.",
        icon: "academic"
    }
];

const admissionSteps = [
    {
        title: "Start a conversation",
        description:
            "Ask our AI assistant about courses, admissions or career opportunities."
    },
    {
        title: "Explore your options",
        description:
            "Receive guidance based on your interests and educational requirements."
    },
    {
        title: "Connect with a counselor",
        description:
            "Share your enquiry if you would like further admission assistance."
    }
];

function Icon({ name, className = "w-6 h-6" }) {

    const paths = {
        book: (
            <>
                <path d="M12 7v14" />
                <path d="M3 4h5a4 4 0 0 1 4 4 4 4 0 0 1 4-4h5v15h-5a4 4 0 0 0-4 2 4 4 0 0 0-4-2H3z" />
            </>
        ),
        career: (
            <>
                <rect x="3" y="7" width="18" height="14" rx="2" />
                <path d="M8 7V3h8v4M3 13h18M10 13v2h4v-2" />
            </>
        ),
        academic: (
            <>
                <path d="m2 10 10-5 10 5-10 5z" />
                <path d="M6 12v5c3 4 9 4 12 0v-5M22 10v7" />
            </>
        ),
        chat: (
            <path d="M21 11.5a9 9 0 0 1-9 9H3l2-5a9 9 0 1 1 16-4z" />
        ),
        arrow: (
            <path d="M4 12h16m-6-6 6 6-6 6" />
        ),
        sparkle: (
            <>
                <path d="m12 3 2.5 6.5L21 12l-6.5 2.5L12 21l-2.5-6.5L3 12l6.5-2.5z" />
            </>
        )
    };

    return (
        <svg
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="1.7"
            strokeLinecap="round"
            strokeLinejoin="round"
            className={className}
            aria-hidden="true"
        >
            {paths[name]}
        </svg>
    );
}

function HomePage() {

    return (

        <div className="min-h-screen bg-slate-50 text-slate-900">

            {/* Navigation */}

            <header className="
                sticky top-0 z-40
                border-b border-slate-200
                bg-white/95 backdrop-blur
            ">

                <nav className="
                    mx-auto max-w-7xl
                    flex items-center justify-between
                    gap-4 px-5 py-4 lg:px-10
                " aria-label="Main navigation">

                    <Link
                        to="/"
                        className="flex items-center gap-3"
                    >

                        <div className="
                            flex h-11 w-11 items-center
                            justify-center rounded-xl
                            bg-blue-600 text-white
                        ">
                            <Icon name="academic" />
                        </div>

                        <div>
                            <p className="font-bold tracking-tight">
                                DOT-NET
                            </p>
                            <p className="text-xs text-slate-500">
                                Institute
                            </p>
                        </div>

                    </Link>

                    <div className="
                        hidden md:flex items-center
                        gap-8 text-sm font-medium
                        text-slate-600
                    ">

                        <a href="#guidance" className="hover:text-blue-600">
                            Explore
                        </a>

                        <a href="#admissions" className="hover:text-blue-600">
                            Admissions
                        </a>

                        <a href="#assistant" className="hover:text-blue-600">
                            AI Assistant
                        </a>

                    </div>

                    <Link
                        to="/chat"
                        className="
                            inline-flex items-center gap-2
                            rounded-xl bg-slate-900
                            px-4 py-3 text-sm font-semibold
                            text-white hover:bg-blue-700
                            transition-colors
                        "
                    >
                        Ask AI
                        <Icon name="arrow" className="w-4 h-4" />
                    </Link>


                    <Link
                        to="/admin/login"
                        className="
                            inline-flex items-center justify-center
                            gap-2 rounded-xl border border-slate-300
                            px-4 py-2.5 text-sm font-semibold
                            text-slate-700
                            hover:border-blue-600
                            hover:bg-blue-50
                            hover:text-blue-700
                            focus-visible:ring-2
                            focus-visible:ring-blue-600
                            focus-visible:ring-offset-2
                            transition-colors
                        "
                    >

                        <svg
                            className="w-4 h-4"
                            viewBox="0 0 24 24"
                            fill="none"
                            stroke="currentColor"
                            strokeWidth="1.7"
                            strokeLinecap="round"
                            strokeLinejoin="round"
                            aria-hidden="true"
                        >

                            <path d="M12 22s8-4 8-11V5l-8-3-8 3v6c0 7 8 11 8 11z" />

                            <path d="m9 12 2 2 4-4" />

                        </svg>

                        Admin Portal

                    </Link>


                </nav>

            </header>

            <main>

                {/* Hero Section */}

                <section className="
                    relative isolate overflow-hidden
                    bg-slate-950 text-white
                ">

                    <div
                        aria-hidden="true"
                        className="
                            absolute -right-32 -top-32
                            h-96 w-96 rounded-full
                            bg-blue-600/20 blur-3xl
                            pointer-events-none
                        "
                    />

                    <div className="
                        relative mx-auto max-w-7xl
                        grid items-center gap-14
                        px-5 py-20
                        lg:grid-cols-2 lg:px-10 lg:py-28
                    ">

                        <div>

                            <div className="
                                inline-flex items-center gap-2
                                rounded-full border border-blue-400/30
                                bg-blue-500/10 px-4 py-2
                                text-sm text-blue-200
                            ">

                                <Icon
                                    name="sparkle"
                                    className="w-4 h-4"
                                />

                                AI-powered admission guidance

                            </div>

                            <h1 className="
                                mt-7 text-4xl font-bold
                                leading-tight tracking-tight
                                sm:text-5xl lg:text-6xl
                            ">

                                Your future starts with

                                <span className="block text-sky-400">
                                    the right guidance.
                                </span>

                            </h1>

                            <p className="
                                mt-6 max-w-xl
                                text-lg leading-relaxed
                                text-slate-300
                            ">

                                Explore learning opportunities,
                                discover career pathways and
                                get personalized admission
                                guidance with the DOT-NET
                                AI Assistant.

                            </p>

                            <div className="
                                mt-8 flex flex-wrap gap-4
                            ">

                                <Link
                                    to="/chat"
                                    className="
                                        inline-flex items-center gap-3
                                        rounded-xl bg-blue-600
                                        px-6 py-4 font-semibold
                                        hover:bg-blue-500
                                        transition-colors
                                    "
                                >

                                    Start a conversation

                                    <Icon
                                        name="arrow"
                                        className="w-5 h-5"
                                    />

                                </Link>

                                <a
                                    href="#guidance"
                                    className="
                                        rounded-xl border
                                        border-slate-600
                                        px-6 py-4 font-semibold
                                        hover:bg-white/10
                                        transition-colors
                                    "
                                >

                                    Explore opportunities

                                </a>

                            </div>

                            <div className="
                                mt-9 flex flex-wrap gap-x-6
                                gap-y-3 text-sm text-slate-400
                            ">

                                <span>Course exploration</span>
                                <span>Career guidance</span>
                                <span>Admission support</span>

                            </div>

                        </div>

                        {/* Assistant Preview */}

                        <div
                            id="assistant"
                            className="
                                rounded-3xl border border-white/10
                                bg-white/5 p-3 sm:p-5
                                shadow-2xl
                            "
                        >

                            <div className="
                                overflow-hidden rounded-2xl
                                bg-white text-slate-900
                            ">

                                <div className="
                                    flex items-center gap-3
                                    bg-slate-900 px-5 py-5
                                    text-white
                                ">

                                    <div className="
                                        flex h-11 w-11 items-center
                                        justify-center rounded-xl
                                        bg-blue-600
                                    ">

                                        <Icon name="sparkle" />

                                    </div>

                                    <div>

                                        <p className="font-semibold">
                                            DOT-NET AI Assistant
                                        </p>

                                        <p className="text-xs text-slate-400">
                                            Your admission companion
                                        </p>

                                    </div>

                                </div>

                                <div className="space-y-5 p-5 sm:p-7">

                                    <div className="
                                        rounded-2xl rounded-tl-sm
                                        bg-slate-100 p-4
                                        text-sm leading-relaxed
                                    ">

                                        Hello! Welcome to DOT-NET
                                        Institute. How can I help
                                        you plan your next step?

                                    </div>

                                    <div className="flex justify-end">

                                        <div className="
                                            max-w-[85%] rounded-2xl
                                            rounded-tr-sm bg-blue-600
                                            p-4 text-sm text-white
                                        ">

                                            Can you help me explore
                                            career-oriented courses?

                                        </div>

                                    </div>

                                    <div className="
                                        rounded-2xl rounded-tl-sm
                                        bg-slate-100 p-4
                                        text-sm leading-relaxed
                                    ">

                                        Absolutely! Tell me about
                                        your interests and educational
                                        background so we can explore
                                        suitable options.

                                    </div>

                                    <Link
                                        to="/chat"
                                        className="
                                            flex items-center
                                            justify-between gap-3
                                            rounded-xl border
                                            border-slate-200 p-4
                                            text-sm font-medium
                                            text-blue-700
                                            hover:bg-blue-50
                                        "
                                    >

                                        Try the AI Assistant

                                        <Icon
                                            name="arrow"
                                            className="w-5 h-5"
                                        />

                                    </Link>

                                    <p className="
                                        text-center text-xs
                                        text-slate-500
                                    ">

                                        Illustrative conversation

                                    </p>

                                </div>

                            </div>

                        </div>

                    </div>

                </section>

                {/* Guidance Categories */}

                <section
                    id="guidance"
                    className="
                        mx-auto max-w-7xl
                        px-5 py-20 lg:px-10
                    "
                >

                    <p className="
                        text-sm font-semibold uppercase
                        tracking-widest text-blue-600
                    ">

                        Discover your possibilities

                    </p>

                    <h2 className="
                        mt-3 text-3xl font-bold
                        tracking-tight sm:text-4xl
                    ">

                        Guidance at every step.

                    </h2>

                    <p className="
                        mt-4 max-w-2xl
                        leading-relaxed text-slate-600
                    ">

                        Make informed educational decisions
                        with assistance tailored to your
                        questions and goals.

                    </p>

                    <div className="
                        mt-10 grid gap-6 md:grid-cols-3
                    ">

                        {guidanceCategories.map((item) => (

                            <article
                                key={item.number}
                                className="
                                    group rounded-2xl border
                                    border-slate-200 bg-white
                                    p-7 shadow-sm
                                    hover:border-blue-300
                                    hover:shadow-lg
                                    transition-all
                                "
                            >

                                <div className="
                                    flex items-center
                                    justify-between
                                ">

                                    <div className="
                                        rounded-xl bg-blue-50
                                        p-3 text-blue-600
                                    ">

                                        <Icon name={item.icon} />

                                    </div>

                                    <span className="
                                        text-sm font-medium
                                        text-slate-400
                                    ">

                                        {item.number}

                                    </span>

                                </div>

                                <h3 className="
                                    mt-6 text-xl font-bold
                                ">

                                    {item.title}

                                </h3>

                                <p className="
                                    mt-3 text-sm leading-relaxed
                                    text-slate-600
                                ">

                                    {item.description}

                                </p>

                                <Link
                                    to="/chat"
                                    className="
                                        mt-6 inline-flex
                                        items-center gap-2
                                        text-sm font-semibold
                                        text-blue-600
                                    "
                                >

                                    Get guidance

                                    <Icon
                                        name="arrow"
                                        className="w-4 h-4"
                                    />

                                </Link>

                            </article>

                        ))}

                    </div>

                </section>

                {/* Admission Workflow */}

                <section
                    id="admissions"
                    className="
                        border-y border-slate-200
                        bg-white
                    "
                >

                    <div className="
                        mx-auto max-w-7xl
                        px-5 py-20 lg:px-10
                    ">

                        <p className="
                            text-sm font-semibold uppercase
                            tracking-widest text-blue-600
                        ">

                            How it works

                        </p>

                        <h2 className="
                            mt-3 text-3xl font-bold
                            tracking-tight sm:text-4xl
                        ">

                            Take your next step with confidence.

                        </h2>

                        <div className="
                            mt-10 grid gap-8 md:grid-cols-3
                        ">

                            {admissionSteps.map((step, index) => (

                                <article
                                    key={step.title}
                                    className="border-t border-slate-200 pt-6"
                                >

                                    <div className="
                                        flex h-10 w-10 items-center
                                        justify-center rounded-full
                                        bg-slate-900 font-semibold
                                        text-white
                                    ">

                                        {index + 1}

                                    </div>

                                    <h3 className="
                                        mt-5 text-lg font-bold
                                    ">

                                        {step.title}

                                    </h3>

                                    <p className="
                                        mt-3 text-sm leading-relaxed
                                        text-slate-600
                                    ">

                                        {step.description}

                                    </p>

                                </article>

                            ))}

                        </div>

                    </div>

                </section>

                {/* Call to Action */}

                <section className="
                    mx-auto max-w-7xl
                    px-5 py-16 lg:px-10
                ">

                    <div className="
                        rounded-3xl bg-blue-700
                        px-7 py-12 text-white
                        md:flex md:items-center
                        md:justify-between md:gap-8
                        lg:px-12
                    ">

                        <div>

                            <h2 className="
                                text-2xl font-bold sm:text-3xl
                            ">

                                Have questions about your future?

                            </h2>

                            <p className="
                                mt-3 max-w-xl text-blue-100
                            ">

                                Start a conversation with our AI
                                assistant and explore your options.

                            </p>

                        </div>

                        <Link
                            to="/chat"
                            className="
                                mt-6 inline-flex shrink-0
                                items-center gap-3 rounded-xl
                                bg-white px-6 py-4
                                font-semibold text-blue-700
                                hover:bg-blue-50 md:mt-0
                            "
                        >

                            Talk to AI

                            <Icon
                                name="chat"
                                className="w-5 h-5"
                            />

                        </Link>

                    </div>

                </section>

            </main>

            {/* Footer */}

            <footer className="bg-slate-950 text-slate-400">

                <div className="
                    mx-auto max-w-7xl
                    px-5 py-10 lg:px-10
                ">

                    <div className="
                        flex flex-col gap-6
                        md:flex-row md:justify-between
                    ">

                        <div>

                            <p className="font-bold text-white">
                                DOT-NET Institute
                            </p>

                            <p className="mt-2 text-sm">
                                AI-powered admission assistance.
                            </p>

                        </div>

                        <div className="
                            flex flex-wrap gap-6 text-sm
                        ">

                            <a href="#guidance" className="hover:text-white">
                                Explore
                            </a>

                            <a href="#admissions" className="hover:text-white">
                                Admissions
                            </a>

                            <Link to="/chat" className="hover:text-white">
                                AI Assistant
                            </Link>


                            <Link
                                to="/admin/login"
                                className="
                                    inline-flex items-center gap-2
                                    hover:text-white
                                    transition-colors
                                "
                            >

                                <svg
                                    className="w-4 h-4"
                                    viewBox="0 0 24 24"
                                    fill="none"
                                    stroke="currentColor"
                                    strokeWidth="1.7"
                                    strokeLinecap="round"
                                    strokeLinejoin="round"
                                    aria-hidden="true"
                                >

                                    <path d="M12 22s8-4 8-11V5l-8-3-8 3v6c0 7 8 11 8 11z" />

                                    <path d="m9 12 2 2 4-4" />

                                </svg>

                                Admin Portal

                            </Link>


                        </div>

                    </div>

                    <div className="
                        mt-8 border-t border-slate-800
                        pt-6 text-xs leading-relaxed
                    ">

                        AI-generated guidance may contain errors.
                        Please confirm important admission details
                        with an authorized institute counselor.

                        <p className="mt-3">

                            © {new Date().getFullYear()} DOT-NET
                            Institute. Demonstration website.

                        </p>

                    </div>

                </div>

            </footer>

            <ChatWidget />

        </div>

    );
}

export default HomePage;