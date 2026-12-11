import { useState } from "react";

import { LEAD_STATUSES } from "../../utils/leadValidation";

const EMPTY_FILTERS = {
    search: "",
    status: "",
    course: ""
};

const inputClass =
    "w-full rounded-lg border border-gray-300 px-3 py-2.5 " +
    "text-sm focus:border-blue-500 focus:outline-none " +
    "focus:ring-2 focus:ring-blue-100 disabled:bg-gray-100";

export default function LeadFilters({
    filters,
    onApply,
    onReset,
    isLoading
}) {

    const [draft, setDraft] = useState({ ...filters });

    function updateField(event) {

        const { name, value } = event.target;

        setDraft((previous) => ({
            ...previous,
            [name]: value
        }));

    }

    function handleSubmit(event) {

        event.preventDefault();

        if (!isLoading) {
            onApply(draft);
        }

    }

    function handleReset() {

        setDraft({ ...EMPTY_FILTERS });

        onReset();

    }

    return (

        <section
            className="rounded-xl bg-white p-5 shadow-md"
            aria-label="Student lead filters"
        >

            <h2 className="text-lg font-semibold text-gray-800">
                Search and Filter Leads
            </h2>

            <p className="mt-1 text-sm text-gray-500">
                Find student enquiries using the available filters.
            </p>

            <form onSubmit={handleSubmit} className="mt-5">

                <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3">

                    <label className="block min-w-0">

                        <span className="mb-2 block text-sm font-medium">
                            Student Name or Phone
                        </span>

                        <input
                            type="search"
                            name="search"
                            value={draft.search}
                            onChange={updateField}
                            maxLength={100}
                            placeholder="Search student..."
                            disabled={isLoading}
                            className={inputClass}
                        />

                    </label>

                    <label className="block min-w-0">

                        <span className="mb-2 block text-sm font-medium">
                            Lead Status
                        </span>

                        <select
                            name="status"
                            value={draft.status}
                            onChange={updateField}
                            disabled={isLoading}
                            className={inputClass}
                        >

                            <option value="">All Statuses</option>

                            {LEAD_STATUSES.map((status) => (

                                <option
                                    key={status.value}
                                    value={status.value}
                                >
                                    {status.label}
                                </option>

                            ))}

                        </select>

                    </label>

                    <label className="block min-w-0">

                        <span className="mb-2 block text-sm font-medium">
                            Course Interest
                        </span>

                        <input
                            type="text"
                            name="course"
                            value={draft.course}
                            onChange={updateField}
                            maxLength={150}
                            placeholder="Enter exact course name"
                            disabled={isLoading}
                            className={inputClass}
                        />

                    </label>

                </div>

                <div className="mt-5 flex flex-wrap gap-3">

                    <button
                        type="submit"
                        disabled={isLoading}
                        className="rounded-lg bg-blue-600 px-5 py-2.5
                        text-sm font-medium text-white hover:bg-blue-700
                        disabled:cursor-not-allowed disabled:opacity-50"
                    >
                        Apply Filters
                    </button>

                    <button
                        type="button"
                        onClick={handleReset}
                        disabled={isLoading}
                        className="rounded-lg border border-gray-300
                        px-5 py-2.5 text-sm font-medium text-gray-700
                        hover:bg-gray-50 disabled:opacity-50"
                    >
                        Reset Filters
                    </button>

                </div>

            </form>

        </section>

    );

}