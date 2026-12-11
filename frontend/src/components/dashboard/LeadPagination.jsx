const PAGE_SIZES = [10, 20, 50, 100];

const buttonClass =
    "rounded-lg border border-gray-300 px-4 py-2 " +
    "text-sm font-medium text-gray-700 hover:bg-gray-50 " +
    "disabled:cursor-not-allowed disabled:opacity-40";

export default function LeadPagination({
    pagination,
    pageSize,
    onPageChange,
    onPageSizeChange,
    isLoading,
    visibleCount
}) {

    if (!pagination) {
        return null;
    }

    const {
        page,
        total_records,
        total_pages
    } = pagination;

    const firstRecord = visibleCount === 0
        ? 0
        : (page - 1) * pageSize + 1;

    const lastRecord = visibleCount === 0
        ? 0
        : firstRecord + visibleCount - 1;

    return (

        <nav
            aria-label="Student lead pagination"
            className="flex flex-wrap items-center justify-between
            gap-4 border-t border-gray-200 px-5 py-4"
        >

            <div className="text-sm text-gray-600">

                Showing {firstRecord.toLocaleString("en-IN")}
                {" – "}
                {lastRecord.toLocaleString("en-IN")}
                {" of "}
                {total_records.toLocaleString("en-IN")} leads

            </div>

            <div className="flex flex-wrap items-center gap-3">

                <label className="flex items-center gap-2 text-sm">

                    Rows per page

                    <select
                        value={pageSize}
                        disabled={isLoading}
                        onChange={(event) =>
                            onPageSizeChange(Number(event.target.value))
                        }
                        className="rounded-lg border border-gray-300
                        bg-white px-2 py-2"
                    >

                        {PAGE_SIZES.map((size) => (

                            <option key={size} value={size}>
                                {size}
                            </option>

                        ))}

                    </select>

                </label>

                <button
                    type="button"
                    disabled={isLoading || page <= 1}
                    onClick={() => onPageChange(page - 1)}
                    className={buttonClass}
                >
                    Previous
                </button>

                <span
                    className="text-sm text-gray-600"
                    aria-live="polite"
                >
                    Page {total_pages === 0 ? 0 : page}
                    {" of "}
                    {total_pages}
                </span>

                <button
                    type="button"
                    disabled={
                        isLoading ||
                        total_pages === 0 ||
                        page >= total_pages ||
                        page >= 100000
                    }
                    onClick={() => onPageChange(page + 1)}
                    className={buttonClass}
                >
                    Next
                </button>

            </div>

        </nav>

    );

}