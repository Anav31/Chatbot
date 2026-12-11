function AnalyticsPanel({
    title,
    description,
    isLoading,
    error,
    onRetry,
    isEmpty = false,
    children
}) {

    return (

        <section
            className="min-w-0 rounded-xl bg-white p-5 shadow-md"
            aria-label={title}
            aria-busy={isLoading}
        >

            {/* Panel Header */}

            <div className="mb-5">

                <h2 className="text-xl font-semibold text-gray-800">
                    {title}
                </h2>

                {description && (
                    <p className="mt-1 text-sm text-gray-500">
                        {description}
                    </p>
                )}

            </div>


            {/* Loading State */}

            {isLoading ? (

                <div
                    role="status"
                    aria-live="polite"
                    className="flex min-h-48 flex-col items-center justify-center gap-3"
                >

                    <div
                        aria-hidden="true"
                        className="h-8 w-8 animate-spin rounded-full border-4 border-blue-100 border-t-blue-600"
                    />

                    <p className="text-sm text-gray-500">
                        Loading analytics...
                    </p>

                </div>

            ) : error ? (

                /* Error State */

                <div
                    role="alert"
                    className="rounded-lg border border-red-200 bg-red-50 p-4"
                >

                    <p className="font-medium text-red-700">
                        Unable to load analytics
                    </p>

                    <p className="mt-2 text-sm text-red-600">
                        {error}
                    </p>

                    <button
                        type="button"
                        onClick={onRetry}
                        className="mt-4 rounded-lg bg-red-600 px-4 py-2 text-sm font-medium text-white hover:bg-red-700 focus-visible:outline-2 focus-visible:outline-offset-2"
                    >
                        Retry
                    </button>

                </div>

            ) : isEmpty ? (

                /* Empty State */

                <div className="flex min-h-48 items-center justify-center rounded-lg bg-gray-50">

                    <p className="text-sm text-gray-500">
                        No analytics data available.
                    </p>

                </div>

            ) : (

                /* Success State */

                children

            )}

        </section>

    );

}

export default AnalyticsPanel;