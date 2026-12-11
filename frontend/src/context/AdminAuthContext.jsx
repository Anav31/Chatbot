
import {
    createContext,
    useCallback,
    useContext,
    useEffect,
    useMemo,
    useRef,
    useState
} from "react";

import axios from "axios";

import {
    ADMIN_UNAUTHORIZED_EVENT
} from "../services/adminApiClient";

import {
    loginAdmin,
    getCurrentAdmin,
    logoutAdmin,
    getAdminApiErrorMessage
} from "../services/adminAuthApi";


// ==========================================
// Administrator Authentication Context
// ==========================================

const AdminAuthContext = createContext(null);


// ==========================================
// Administrator Authentication Provider
// ==========================================

export function AdminAuthProvider({ children }) {

    const [admin, setAdmin] = useState(null);

    const [status, setStatus] = useState(
        "checking"
    );

    const [error, setError] = useState("");

    const [isSubmitting, setIsSubmitting] =
        useState(false);


    // Authentication operation tracking

    const activeRequestRef = useRef(null);

    const operationRef = useRef(null);

    const requestVersionRef = useRef(0);


    // ==========================================
    // Cancel Existing Authentication Request
    // ==========================================

    const cancelActiveRequest = useCallback(() => {

        requestVersionRef.current += 1;

        activeRequestRef.current?.abort();

        activeRequestRef.current = null;

        operationRef.current = null;

    }, []);


    // ==========================================
    // Start Authentication Operation
    // ==========================================

    const startOperation = useCallback(
        (operation) => {

            cancelActiveRequest();

            const controller = new AbortController();

            activeRequestRef.current = controller;

            operationRef.current = operation;

            return {
                controller,
                version: requestVersionRef.current
            };

        },
        [cancelActiveRequest]
    );


    // ==========================================
    // Verify Current Authentication Operation
    // ==========================================

    const isCurrentOperation = useCallback(
        (version) => {

            return (
                requestVersionRef.current === version
            );

        },
        []
    );


    // ==========================================
    // Finish Authentication Operation
    // ==========================================

    const finishOperation = useCallback(
        (version) => {

            if (!isCurrentOperation(version)) {
                return;
            }

            activeRequestRef.current = null;

            operationRef.current = null;

            setIsSubmitting(false);

        },
        [isCurrentOperation]
    );


    // ==========================================
    // Restore Existing Administrator Session
    // ==========================================

    const restoreSession = useCallback(async () => {

        if (operationRef.current) {
            return false;
        }

        const { controller, version } =
            startOperation("restore");

        setAdmin(null);

        setStatus("checking");

        setError("");

        try {

            const identity = await getCurrentAdmin(
                controller.signal
            );

            if (!isCurrentOperation(version)) {
                return false;
            }

            setAdmin(identity);

            setStatus("authenticated");

            return true;

        } catch (requestError) {

            if (
                axios.isCancel(requestError) ||
                !isCurrentOperation(version)
            ) {
                return false;
            }

            setAdmin(null);

            if (
                requestError.response?.status === 401
            ) {

                setStatus("unauthenticated");

                setError("");

            } else {

                setStatus("unavailable");

                setError(
                    getAdminApiErrorMessage(
                        requestError
                    )
                );

            }

            return false;

        } finally {

            finishOperation(version);

        }

    }, [
        startOperation,
        isCurrentOperation,
        finishOperation
    ]);


    // ==========================================
    // Administrator Login
    // ==========================================

    const login = useCallback(
        async (username, password) => {

            if (operationRef.current) {
                return false;
            }

            const { controller, version } =
                startOperation("login");

            setAdmin(null);

            setStatus("checking");

            setError("");

            setIsSubmitting(true);

            try {

                await loginAdmin(
                    username,
                    password,
                    controller.signal
                );

                if (!isCurrentOperation(version)) {
                    return false;
                }

                // Confirm that the browser accepted
                // the backend-issued session cookie.

                const identity = await getCurrentAdmin(
                    controller.signal
                );

                if (!isCurrentOperation(version)) {
                    return false;
                }

                setAdmin(identity);

                setStatus("authenticated");

                return true;

            } catch (requestError) {

                if (
                    axios.isCancel(requestError) ||
                    !isCurrentOperation(version)
                ) {
                    return false;
                }

                setAdmin(null);

                const responseStatus =
                    requestError.response?.status;

                const knownRejection = [
                    400,
                    401,
                    403,
                    413,
                    422,
                    429
                ].includes(responseStatus);

                setStatus(
                    knownRejection
                        ? "unauthenticated"
                        : "unavailable"
                );

                const cookieVerificationFailed =
                    requestError.config?.url ===
                        "/admin/auth/me" &&
                    responseStatus === 401;

                setError(
                    cookieVerificationFailed
                        ? "Unable to establish a secure administrator session. Please check your browser settings and try again."
                        : getAdminApiErrorMessage(
                            requestError,
                            "login"
                        )
                );

                return false;

            } finally {

                finishOperation(version);

            }

        },
        [
            startOperation,
            isCurrentOperation,
            finishOperation
        ]
    );


    // ==========================================
    // Administrator Logout
    // ==========================================

    const logout = useCallback(async () => {

        if (operationRef.current) {
            return false;
        }

        const { controller, version } =
            startOperation("logout");

        // Immediately remove access to protected UI.

        setAdmin(null);

        setStatus("checking");

        setError("");

        setIsSubmitting(true);

        try {

            await logoutAdmin(controller.signal);

            if (!isCurrentOperation(version)) {
                return false;
            }

            setStatus("unauthenticated");

            return true;

        } catch (requestError) {

            if (
                axios.isCancel(requestError) ||
                !isCurrentOperation(version)
            ) {
                return false;
            }

            if (
                requestError.response?.status === 401
            ) {

                setStatus("unauthenticated");

                return true;

            }

            setStatus("unavailable");

            setError(
                "Logout could not be confirmed. Please reconnect and retry logout."
            );

            return false;

        } finally {

            finishOperation(version);

        }

    }, [
        startOperation,
        isCurrentOperation,
        finishOperation
    ]);


    // ==========================================
    // Unauthorized Session Event Handling
    // ==========================================

        
    useEffect(() => {

        let disposed = false;

        const handleUnauthorized = () => {

            // Active authentication operations handle
            // their own HTTP responses.

            if (operationRef.current) {
                return;
            }

            cancelActiveRequest();

            setAdmin(null);

            setStatus("unauthenticated");

            setIsSubmitting(false);

            setError(
                "Your administrator session has expired. Please sign in again."
            );

        };

        window.addEventListener(
            ADMIN_UNAUTHORIZED_EVENT,
            handleUnauthorized
        );

        // Defer initial session restoration until
        // the effect setup has completed.

        queueMicrotask(() => {

            if (!disposed) {

                void restoreSession();

            }

        });

        return () => {

            disposed = true;

            window.removeEventListener(
                ADMIN_UNAUTHORIZED_EVENT,
                handleUnauthorized
            );

            cancelActiveRequest();

        };

    }, [
        restoreSession,
        cancelActiveRequest
    ]);


    // ==========================================
    // Clear Authentication Error
    // ==========================================

    const clearError = useCallback(() => {

        setError("");

    }, []);


    // ==========================================
    // Authentication Context Value
    // ==========================================

    const value = useMemo(() => ({

        admin,

        status,

        error,

        isSubmitting,

        isAuthenticated:
            status === "authenticated" &&
            admin !== null,

        isChecking:
            status === "checking",

        login,

        logout,

        restoreSession,

        clearError

    }), [
        admin,
        status,
        error,
        isSubmitting,
        login,
        logout,
        restoreSession,
        clearError
    ]);


    return (

        <AdminAuthContext.Provider value={value}>

            {children}

        </AdminAuthContext.Provider>

    );

}


// ==========================================
// Administrator Authentication Hook
// ==========================================

// eslint-disable-next-line react-refresh/only-export-components
export function useAdminAuth() {

    const context = useContext(AdminAuthContext);

    if (!context) {

        throw new Error(
            "useAdminAuth must be used within an AdminAuthProvider."
        );

    }

    return context;

}
