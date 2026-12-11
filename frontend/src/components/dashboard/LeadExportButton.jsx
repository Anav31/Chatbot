import { useEffect, useRef, useState } from "react";

import { downloadLeadsCsv } from "../../services/leadApi";

import {
    getAdminApiErrorMessage
} from "../../services/adminAuthApi";

export default function LeadExportButton({
    filters = {},
    label = "Download CSV",
    disabled = false
}) {

    const [isDownloading, setIsDownloading] = useState(false);

    const [error, setError] = useState("");

    const [message, setMessage] = useState("");

    const activeRequest = useRef(null);

    useEffect(() => {

        return () => {

            activeRequest.current?.abort();

        };

    }, []);

    async function handleDownload() {

        if (disabled || activeRequest.current) {
            return;
        }

        const controller = new AbortController();

        activeRequest.current = controller;

        setIsDownloading(true);

        setError("");

        setMessage("");

        try {

            const downloaded = await downloadLeadsCsv(
                filters,
                controller.signal
            );

            if (downloaded && !controller.signal.aborted) {

                setMessage("CSV download initiated.");

            }

        } catch (requestError) {

            if (!controller.signal.aborted) {

                setError(
                    getAdminApiErrorMessage(requestError)
                );

            }

        } finally {

            if (activeRequest.current === controller) {

                activeRequest.current = null;

            }

            if (!controller.signal.aborted) {

                setIsDownloading(false);

            }

        }

    }

    return (

        <div className="min-w-0">

            <button
                type="button"
                onClick={handleDownload}
                disabled={disabled || isDownloading}
                aria-busy={isDownloading}
                className="inline-flex items-center justify-center
                gap-2 rounded-lg bg-emerald-600 px-4 py-2.5
                text-sm font-medium text-white hover:bg-emerald-700
                disabled:cursor-not-allowed disabled:opacity-50"
            >

                <span aria-hidden="true">↓</span>

                {isDownloading ? "Preparing CSV..." : label}

            </button>

            {error && (

                <p
                    role="alert"
                    className="mt-2 max-w-xs text-xs text-red-600"
                >
                    {error}
                </p>

            )}

            {message && (

                <p
                    role="status"
                    className="mt-2 text-xs text-emerald-700"
                >
                    {message}
                </p>

            )}

        </div>

    );

}