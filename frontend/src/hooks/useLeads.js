import { useEffect, useState } from "react";

import { getPaginatedLeads } from "../services/leadApi";

import {
    validatePaginatedLeads
} from "../utils/leadValidation";

import {
    getAdminApiErrorMessage
} from "../services/adminAuthApi";


// ==========================================
// Default Lead Management Configuration
// ==========================================

const DEFAULT_FILTERS = Object.freeze({

    search: "",

    status: "",

    course: ""

});

const DEFAULT_PAGE_SIZE = 20;


// ==========================================
// Student Lead Management Hook
// ==========================================

export default function useLeads() {

    const [filters, setFilters] = useState({
        ...DEFAULT_FILTERS
    });

    const [page, setPage] = useState(1);

    const [pageSize, setPageSize] = useState(
        DEFAULT_PAGE_SIZE
    );

    const [leads, setLeads] = useState([]);

    const [pagination, setPagination] = useState(null);

    const [isLoading, setIsLoading] = useState(true);

    const [error, setError] = useState("");

    const [retryCount, setRetryCount] = useState(0);


    // ==========================================
    // Retrieve Student Leads
    // ==========================================

    useEffect(() => {

        const controller = new AbortController();

        async function loadLeads() {

            try {

                const response = await getPaginatedLeads(

                    filters,

                    page,

                    pageSize,

                    controller.signal

                );

                if (controller.signal.aborted) {
                    return;
                }

                const result = validatePaginatedLeads(
                    response
                );

                if (
                    result.pagination.page !== page ||
                    result.pagination.page_size !== pageSize
                ) {
                    throw new Error(
                        "Unexpected lead pagination response."
                    );
                }

                setLeads(result.leads);

                setPagination(result.pagination);

                setError("");

            } catch (requestError) {

                if (controller.signal.aborted) {
                    return;
                }

                setLeads([]);

                setPagination(null);

                setError(
                    getAdminApiErrorMessage(requestError)
                );

            } finally {

                if (!controller.signal.aborted) {
                    setIsLoading(false);
                }

            }

        }

        loadLeads();

        return () => {
            controller.abort();
        };

    }, [filters, page, pageSize, retryCount]);


    // ==========================================
    // Prepare Next Request
    // ==========================================

    function prepareRequest() {

        setIsLoading(true);

        setError("");

        setLeads([]);

        setPagination(null);

    }


    // ==========================================
    // Apply Search and Filters
    // ==========================================

    function applyFilters(nextFilters) {

        const normalizedFilters = {

            search: nextFilters.search?.trim() || "",

            status: nextFilters.status || "",

            course: nextFilters.course?.trim() || ""

        };

        prepareRequest();

        setPage(1);

        setFilters(normalizedFilters);

    }


    // ==========================================
    // Reset Filters
    // ==========================================

    function resetFilters() {

        applyFilters(DEFAULT_FILTERS);

    }


    // ==========================================
    // Page Navigation
    // ==========================================

    function changePage(nextPage) {

        if (
            isLoading ||
            !Number.isSafeInteger(nextPage) ||
            nextPage < 1 ||
            nextPage === page ||
            !pagination ||
            nextPage > pagination.total_pages
        ) {
            return;
        }

        prepareRequest();

        setPage(nextPage);

    }


    // ==========================================
    // Change Page Size
    // ==========================================

    function changePageSize(nextPageSize) {

        if (
            isLoading ||
            ![10, 20, 50, 100].includes(nextPageSize) ||
            nextPageSize === pageSize
        ) {
            return;
        }

        prepareRequest();

        setPage(1);

        setPageSize(nextPageSize);

    }


    // ==========================================
    // Retry or Refresh
    // ==========================================

    function retry() {

        if (isLoading) {
            return;
        }

        prepareRequest();

        setRetryCount((previous) => previous + 1);

    }


    // ==========================================
    // Hook Interface
    // ==========================================

    return {

        leads,

        pagination,

        filters,

        page,

        pageSize,

        isLoading,

        error,

        applyFilters,

        resetFilters,

        changePage,

        changePageSize,

        retry

    };

}