
import {
    useRef,
    useState
} from "react";

import {
    Link,
    Navigate
} from "react-router-dom";

import {
    useAdminAuth
} from "../context/AdminAuthContext";


// ==========================================
// Administrator Login Page
// ==========================================

export default function AdminLoginPage() {

    const {
        status,
        error,
        isAuthenticated,
        isChecking,
        isSubmitting,
        login,
        logout,
        restoreSession,
        clearError
    } = useAdminAuth();


    // ==========================================
    // Login Form State
    // ==========================================

    const [username, setUsername] = useState("");

    const [password, setPassword] = useState("");

    const [showPassword, setShowPassword] =
        useState(false);

    const [validationError, setValidationError] =
        useState("");

    const submissionLockRef = useRef(false);

    const busy = isChecking || isSubmitting;

    const displayedError =
        validationError || error;


    // ==========================================
    // Input Change Handling
    // ==========================================

    function handleUsernameChange(event) {

        setUsername(event.target.value);

        setValidationError("");

        clearError();

    }


    function handlePasswordChange(event) {

        setPassword(event.target.value);

        setValidationError("");

        clearError();

    }


    // ==========================================
    // Login Form Submission
    // ==========================================

    async function handleSubmit(event) {

        event.preventDefault();

        if (
            busy ||
            submissionLockRef.current ||
            status === "unavailable"
        ) {
            return;
        }

        setValidationError("");

        clearError();

        const normalizedUsername =
            username.trim();

        if (
            !/^[A-Za-z0-9_.-]{3,64}$/.test(
                normalizedUsername
            )
        ) {

            setValidationError(
                "Enter a valid username containing 3–64 letters, numbers, dots, underscores or hyphens."
            );

            return;

        }

        if (
            !password.trim() ||
            password.length > 128
        ) {

            setValidationError(
                "Please enter a valid password."
            );

            return;

        }

        submissionLockRef.current = true;

        try {

            await login(
                normalizedUsername,
                password
            );

        } finally {

            setPassword("");

            setShowPassword(false);

            submissionLockRef.current = false;

        }

    }


    // ==========================================
    // Authenticated Administrator Redirect
    // ==========================================

    if (isAuthenticated) {

        return (
            <Navigate
                to="/admin"
                replace
            />
        );

    }


    // ==========================================
    // Administrator Login Interface
    // ==========================================

    return (

        <div className="min-h-screen bg-slate-100 flex flex-col">

            {/* Administration Header */}

            <header className="bg-white border-b border-slate-200">

                <div className="max-w-7xl mx-auto px-5 sm:px-8 py-5 flex items-center gap-3">

                    <div className="w-12 h-12 rounded-xl bg-[#142c4e] text-white flex items-center justify-center font-bold text-xl">

                        D

                    </div>

                    <div>

                        <h1 className="text-base sm:text-lg font-bold tracking-wide text-[#142c4e]">

                            DOTNET INSTITUTE

                        </h1>

                        <p className="text-xs sm:text-sm text-slate-500">

                            Administration Portal

                        </p>

                    </div>

                </div>

            </header>


            {/* Main Login Section */}

            <main className="flex-1 flex items-center justify-center px-4 py-10 sm:py-16">

                <section
                    aria-labelledby="admin-login-heading"
                    className="w-full max-w-md bg-white rounded-2xl border border-slate-200 shadow-lg p-6 sm:p-9"
                >

                    {/* Login Heading */}

                    <div className="text-center mb-8">

                        <div className="w-16 h-16 mx-auto mb-5 rounded-2xl bg-slate-100 flex items-center justify-center text-[#142c4e]">

                            <svg
                                className="w-8 h-8"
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

                        </div>

                        <h2
                            id="admin-login-heading"
                            className="text-2xl sm:text-3xl font-bold text-[#142c4e]"
                        >

                            Administrator Login

                        </h2>

                        <p className="mt-3 text-sm leading-relaxed text-slate-500">

                            Sign in to securely access your
                            administration dashboard.

                        </p>

                    </div>


                    {/* Authentication Error */}

                    {displayedError && (

                        <div
                            role="alert"
                            className="mb-5 rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700"
                        >

                            {displayedError}

                        </div>

                    )}


                    {/* Authentication Service Recovery */}

                    {status === "unavailable" && (

                        <div className="mb-5 rounded-lg border border-amber-200 bg-amber-50 p-4">

                            <p className="text-sm text-amber-900">

                                Administrator session status
                                could not be verified.

                            </p>

                            <button
                                type="button"
                                disabled={busy}
                                onClick={() => void restoreSession()}
                                className="mt-3 w-full rounded-lg bg-[#142c4e] px-4 py-2.5 text-sm font-medium text-white hover:bg-[#203f68] disabled:opacity-50"
                            >

                                Retry connection

                            </button>

                            <button
                                type="button"
                                disabled={busy}
                                onClick={() => void logout()}
                                className="mt-2 w-full rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-50"
                            >

                                End existing session

                            </button>

                        </div>

                    )}


                    {/* Administrator Login Form */}

                    <form
                        onSubmit={handleSubmit}
                        aria-busy={busy}
                        className="space-y-5"
                    >

                        {/* Username Field */}

                        <div>

                            <label
                                htmlFor="admin-username"
                                className="block mb-2 text-sm font-semibold text-slate-700"
                            >

                                Username

                            </label>

                            <input
                                id="admin-username"
                                name="username"
                                type="text"
                                autoComplete="username"
                                autoCapitalize="none"
                                spellCheck={false}
                                maxLength={64}
                                required
                                disabled={
                                    busy ||
                                    status === "unavailable"
                                }
                                value={username}
                                onChange={handleUsernameChange}
                                placeholder="Enter your username"
                                className="w-full rounded-lg border border-slate-300 px-4 py-3 text-sm text-slate-800 outline-none transition focus:border-[#142c4e] focus:ring-2 focus:ring-slate-200 disabled:bg-slate-100"
                            />

                        </div>


                        {/* Password Field */}

                        <div>

                            <label
                                htmlFor="admin-password"
                                className="block mb-2 text-sm font-semibold text-slate-700"
                            >

                                Password

                            </label>

                            <div className="relative">

                                <input
                                    id="admin-password"
                                    name="password"
                                    type={
                                        showPassword
                                            ? "text"
                                            : "password"
                                    }
                                    autoComplete="current-password"
                                    maxLength={128}
                                    required
                                    disabled={
                                        busy ||
                                        status === "unavailable"
                                    }
                                    value={password}
                                    onChange={handlePasswordChange}
                                    placeholder="Enter your password"
                                    className="w-full rounded-lg border border-slate-300 px-4 py-3 pr-12 text-sm text-slate-800 outline-none transition focus:border-[#142c4e] focus:ring-2 focus:ring-slate-200 disabled:bg-slate-100"
                                />

                                <button
                                    type="button"
                                    disabled={busy}
                                    onClick={() =>
                                        setShowPassword(
                                            previous => !previous
                                        )
                                    }
                                    aria-label={
                                        showPassword
                                            ? "Hide password"
                                            : "Show password"
                                    }
                                    className="absolute inset-y-0 right-0 flex items-center px-3 text-slate-500 hover:text-[#142c4e] focus-visible:outline-2 focus-visible:outline-[#142c4e]"
                                >

                                    <svg
                                        className="w-5 h-5"
                                        viewBox="0 0 24 24"
                                        fill="none"
                                        stroke="currentColor"
                                        strokeWidth="1.7"
                                        strokeLinecap="round"
                                        strokeLinejoin="round"
                                        aria-hidden="true"
                                    >

                                        <path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z" />

                                        <circle
                                            cx="12"
                                            cy="12"
                                            r="3"
                                        />

                                        {showPassword && (

                                            <path d="m3 3 18 18" />

                                        )}

                                    </svg>

                                </button>

                            </div>

                        </div>


                        {/* Login Submission Button */}

                        <button
                            type="submit"
                            disabled={
                                busy ||
                                status === "unavailable"
                            }
                            className="w-full rounded-lg bg-[#142c4e] px-4 py-3.5 text-sm font-semibold text-white flex items-center justify-center gap-2 transition hover:bg-[#203f68] focus-visible:ring-2 focus-visible:ring-offset-2 focus-visible:ring-[#142c4e] disabled:cursor-not-allowed disabled:opacity-60"
                        >

                            {busy && (

                                <span
                                    aria-hidden="true"
                                    className="w-4 h-4 rounded-full border-2 border-white/40 border-t-white motion-safe:animate-spin"
                                />

                            )}

                            {isSubmitting
                                ? "Processing..."
                                : isChecking
                                    ? "Verifying session..."
                                    : "Sign in"
                            }

                        </button>

                    </form>


                    {/* Security Notice */}

                    <div className="mt-6 flex items-center justify-center gap-2 text-xs text-slate-500">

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

                            <rect
                                x="5"
                                y="10"
                                width="14"
                                height="11"
                                rx="2"
                            />

                            <path d="M8 10V7a4 4 0 0 1 8 0v3" />

                        </svg>

                        Authorized personnel only

                    </div>


                    {/* Return to Public Website */}

                    <div className="mt-6 pt-6 border-t border-slate-200 text-center">

                        <Link
                            to="/"
                            className="inline-flex items-center gap-2 text-sm font-medium text-[#142c4e] hover:underline"
                        >

                            <span aria-hidden="true">

                                ←

                            </span>

                            Return to website

                        </Link>

                    </div>

                </section>

            </main>


            {/* Administration Footer */}

            <footer className="px-4 py-5 text-center text-xs text-slate-500">

                © {new Date().getFullYear()} Dotnet Institute.
                All rights reserved.

            </footer>

        </div>

    );

}
