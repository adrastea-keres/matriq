import {useMutation, useQuery, useQueryClient} from "@tanstack/react-query";

import type {
    CreateFilterMutationRequest,
    DeleteFilterRequest,
    GetFiltersRequest,
    UpdateFilterMutationRequest,
} from "../schemas/filterSchemas.ts";
import {filterService} from "../services/filter.service.ts";

export const filterKeys = {
    all: ["filters"] as const,

    lists: () => [...filterKeys.all, "list"] as const,

    list: (datasetId: string | null) => [...filterKeys.lists(), datasetId] as const,
};



export function useFilters(datasetId: string | null) {
    return useQuery({
        queryKey: filterKeys.list(datasetId),
        queryFn: () => {
            if (!datasetId) throw new Error("A dataset must be selected to fetch filters.");

            const request: GetFiltersRequest = {dataset_id: datasetId};
            return filterService.getFilters(request);
        },
        enabled: datasetId !== null,
    });
}



export function useCreateFilter() {
    const queryClient = useQueryClient();

    return useMutation({
        mutationFn: (request: CreateFilterMutationRequest) =>
            filterService.createFilter(request),
        onSuccess: async (_, request) => {
            await queryClient.invalidateQueries({
                queryKey: filterKeys.list(request.dataset_id),
            });
        },
    });
}



export function useUpdateFilter() {
    const queryClient = useQueryClient();

    return useMutation({
        mutationFn: (request: UpdateFilterMutationRequest) =>
            filterService.updateFilter(request),
        onSuccess: async (_, request) => {
            await queryClient.invalidateQueries({
                queryKey: filterKeys.list(request.dataset_id),
            });
        },
    });
}



export function useDeleteFilter() {
    const queryClient = useQueryClient();

    return useMutation({
        mutationFn: (request: DeleteFilterRequest) =>
            filterService.deleteFilter(request),
        onSuccess: async (_, request) => {
            await queryClient.invalidateQueries({
                queryKey: filterKeys.list(request.dataset_id),
            });
        },
    });
}