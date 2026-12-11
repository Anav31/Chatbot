import { useEffect, useRef, useState } from "react";

import { updateLeadStatus } from "../../services/leadApi";

import {
    LEAD_STATUSES,
    getLeadStatusLabel
} from "../../utils/leadValidation";

import {
    getAdminApiErrorMessage
} from "../../services/adminAuthApi";


// ==========================================
// Lead Status Styling
// ==========================================

const STATUS_COLORS = {

    new: "bg-blue-100 text-blue-700",

    contacted: "bg-yellow-100 text-yellow-700",

    interested: "bg-green-100 text-green-700",

    follow_up: "bg-purple-100 text-purple-700",

    admitted: "bg-emerald-100 text-emerald-700",

    closed: "bg-red-100 text-red-700"

};


// ==========================================
// Lead Status Editor
// ==========================================

export default function LeadStatusEditor({
    leadId,
    currentStatus,
    onUpdated,
    disabled = false
}) {

    const [selectedStatus, setSelectedStatus] = useState(
        currentStatus
    );

    const [isEditing, setIsEditing] = useState(false);

    const [isSaving, setIsSaving] = useState(false);

    const [error, setError] = useState("");

    const activeRequest = useRef(null);


    // ==========================================
    // Request Cleanup
    // ==========================================

    useEffect(() => {

        return () => {

            activeRequest.current?.abort();

        };

    }, []);


    // ==========================================
    // Start Status Editing
    // ==========================================

    function handleEdit() {

        if (disabled || activeRequest.current) {
            return;
        }

        setSelectedStatus(currentStatus);

        setError("");

        setIsEditing(true);

    }


    // ==========================================
    // Cancel Status Editing
    // ==========================================

    function handleCancel() {

        if (activeRequest.current) {
            return;
        }

        setSelectedStatus(currentStatus);

        setError("");

        setIsEditing(false);

    }


    // ==========================================
    // Save Lead Status
    // ==========================================

    async function handleSave() {

        if (
            disabled ||
            activeRequest.current ||
            selectedStatus === currentStatus ||
            !LEAD_STATUSES.some(
                (item) => item.value === selectedStatus
            )
        ) {
            return;
        }

        const confirmed = window.confirm(

            `Update lead #${leadId} from ` +
            `"${getLeadStatusLabel(currentStatus)}" to ` +
            `"${getLeadStatusLabel(selectedStatus)}"?`

        );

        if (!confirmed) {
            return;
        }

        const controller = new AbortController();

        activeRequest.current = controller;

        setIsSaving(true);

        setError("");

        let result;

        try {

            result = await updateLeadStatus(

                leadId,

                selectedStatus,

                controller.signal

            );

        } catch (requestError) {

            if (!controller.signal.aborted) {

                setError(

                    getAdminApiErrorMessage(
                        requestError,
                        "lead_status_update"
                    )

                );

            }

        } finally {

            if (activeRequest.current === controller) {

                activeRequest.current = null;

            }

            if (!controller.signal.aborted) {

                setIsSaving(false);

            }

        }

        if (result && !controller.signal.aborted) {

            setIsEditing(false);

            onUpdated(result);

        }

    }


    // ==========================================
    // Read-Only Status Display
    // ==========================================

    if (!isEditing) {

        return (

            <div className="flex flex-col items-start gap-2">

                <span
                    className={`rounded-full px-3 py-1
                    text-xs font-medium ${
                        STATUS_COLORS[currentStatus] ||
                        "bg-gray-100 text-gray-600"
                    }`}
                >

                    {getLeadStatusLabel(currentStatus)}

                </span>

                <button
                    type="button"
                    onClick={handleEdit}
                    disabled={disabled}
                    aria-label={`Edit status for lead ${leadId}`}
                    className="text-xs font-medium text-blue-600
                    hover:text-blue-800 hover:underline
                    disabled:cursor-not-allowed disabled:opacity-50"
                >

                    Edit Status

                </button>

            </div>

        );

    }


    // ==========================================
    // Status Editing Interface
    // ==========================================

    return (

        <div
            className="min-w-44 space-y-2"
            aria-busy={isSaving}
        >

            <select
                value={selectedStatus}
                onChange={(event) =>
                    setSelectedStatus(event.target.value)
                }
                disabled={disabled || isSaving}
                aria-label={`Select status for lead ${leadId}`}
                className="w-full rounded-lg border border-gray-300
                bg-white px-3 py-2 text-sm focus:border-blue-500
                focus:outline-none focus:ring-2 focus:ring-blue-100"
            >

                {!LEAD_STATUSES.some(
                    (item) => item.value === currentStatus
                ) && (

                    <option value={currentStatus} disabled>
                        Unknown
                    </option>

                )}

                {LEAD_STATUSES.map((status) => (

                    <option
                        key={status.value}
                        value={status.value}
                    >

                        {status.label}

                    </option>

                ))}

            </select>

            <div className="flex flex-wrap gap-2">

                <button
                    type="button"
                    onClick={handleSave}
                    disabled={
                        disabled ||
                        isSaving ||
                        selectedStatus === currentStatus
                    }
                    className="rounded-md bg-blue-600 px-3 py-1.5
                    text-xs font-medium text-white hover:bg-blue-700
                    disabled:cursor-not-allowed disabled:opacity-50"
                >

                    {isSaving ? "Saving..." : "Save"}

                </button>

                <button
                    type="button"
                    onClick={handleCancel}
                    disabled={isSaving}
                    className="rounded-md border border-gray-300
                    px-3 py-1.5 text-xs font-medium text-gray-600
                    hover:bg-gray-50 disabled:opacity-50"
                >

                    Cancel

                </button>

            </div>

            {error && (

                <p
                    role="alert"
                    className="max-w-56 whitespace-normal
                    break-words text-xs text-red-600"
                >

                    {error}

                </p>

            )}

        </div>

    );

}