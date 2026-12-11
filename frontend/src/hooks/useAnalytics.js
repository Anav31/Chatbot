import { useEffect, useState } from "react";

import { getAdminApiErrorMessage } from "../services/adminAuthApi";


// ==========================================
// Reusable Analytics Hook
// ==========================================

export default function useAnalytics(fetchAnalytics, validateResponse) {

    const [data, setData] = useState(null);

    const [isLoading, setIsLoading] = useState(true);

    const [error, setError] = useState("");

    const [retryCount, setRetryCount] = useState(0);


    // ==========================================
    // Fetch Analytics
    // ==========================================

    useEffect(() => {

        const controller = new AbortController();

        async function loadAnalytics() {

            try {

                const response = await fetchAnalytics(
                    controller.signal
                );

                if (controller.signal.aborted) {
                    return;
                }

                if (response?.success !== true) {
                    throw new Error("Invalid analytics response.");
                }

                const validatedData = validateResponse(response);

                setData(validatedData);

                setError("");

            } catch (requestError) {

                if (controller.signal.aborted) {
                    return;
                }

                setData(null);

                setError(
                    getAdminApiErrorMessage(requestError)
                );

            } finally {

                if (!controller.signal.aborted) {
                    setIsLoading(false);
                }

            }

        }

        loadAnalytics();

        return () => {
            controller.abort();
        };

    }, [fetchAnalytics, validateResponse, retryCount]);


    // ==========================================
    // Retry Failed Request
    // ==========================================

    function retry() {

        if (isLoading) {
            return;
        }

        setData(null);

        setError("");

        setIsLoading(true);

        setRetryCount((previous) => previous + 1);

    }


    return {

        data,

        isLoading,

        error,

        retry

    };

}