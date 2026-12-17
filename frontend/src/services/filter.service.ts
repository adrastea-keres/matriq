import {
    createFilterMutationRequestSchema,
    createFilterResponseSchema,
    deleteFilterRequestSchema,
    getFiltersRequestSchema,
    getFiltersResponseSchema,
    updateFilterMutationRequestSchema,
    updateFilterResponseSchema,
    type CreateFilterMutationRequest,
    type DeleteFilterRequest,
    type GetFiltersRequest,
    type UpdateFilterMutationRequest,
} from "../schemas/filterSchemas.ts";

const API_URL = import.meta.env.VITE_API_URL;

export const filterService = {
    async getFilters(request: GetFiltersRequest) {
        const validatedRequest = getFiltersRequestSchema.parse(request);
        const response: Response = await fetch(
            `${API_URL}/datasets/${validatedRequest.dataset_id}/filters`,
        );

        if (!response.ok) {
            throw new Error("Failed to fetch filters.");
        }

        const data: unknown = await response.json();
        return getFiltersResponseSchema.parse(data);
    },

    async createFilter(request: CreateFilterMutationRequest) {
        const validatedRequest = createFilterMutationRequestSchema.parse(request);
        const {dataset_id, ...filterRequest} = validatedRequest;
        const response: Response = await fetch(
            `${API_URL}/datasets/${dataset_id}/filters`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify(filterRequest),
            },
        );

        if (!response.ok) {
            const body = await response.json();
            throw new Error(String(body.detail ?? "Failed to create filter."));
        }

        const data: unknown = await response.json();
        return createFilterResponseSchema.parse(data);
    },

    async updateFilter(request: UpdateFilterMutationRequest) {
        const validatedRequest = updateFilterMutationRequestSchema.parse(request);
        const {dataset_id, filter_id, ...filterRequest} = validatedRequest;
        const response: Response = await fetch(
            `${API_URL}/datasets/${dataset_id}/filters/${filter_id}`,
            {
                method: "PATCH",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify(filterRequest),
            },
        );

        if (!response.ok) {
            throw new Error("Failed to update filter.");
        }

        const data: unknown = await response.json();
        return updateFilterResponseSchema.parse(data);
    },

    async deleteFilter(request: DeleteFilterRequest) {
        const validatedRequest = deleteFilterRequestSchema.parse(request);
        const response: Response = await fetch(
            `${API_URL}/datasets/${validatedRequest.dataset_id}/filters/${validatedRequest.filter_id}`,
            {method: "DELETE"},
        );

        if (!response.ok) {
            throw new Error("Failed to delete filter.");
        }
    },
};