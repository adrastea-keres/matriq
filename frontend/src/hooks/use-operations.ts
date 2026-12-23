import {useMutation, useQuery, useQueryClient} from "@tanstack/react-query";
import {operationService} from "../services/operation.service.ts";
import type {
    DeleteOperationResultRequest,
    AddOperationRequest,
} from "../schemas/operationSchemas.ts";


export const operationKeys = {
    all: ["operations"] as const,

    definitions: ["operation-definitions"] as const, // Reserved for operation definitions

    lists: () => [...operationKeys.all, "list"] as const,

    results: () => [...operationKeys.all, "results"] as const,

    detail: (operationId: string) =>
        [...operationKeys.all, "detail", operationId] as const,
};



export function useOperationDefinitions() {
    return useQuery({
        queryKey: operationKeys.definitions,
        queryFn: operationService.getOperationDefinitions,
    });
}

export function useOperationResults() {
    return useQuery({
        queryKey: operationKeys.results(),
        queryFn: operationService.getOperationResults,
    });
}

export function useAddOperation() {
    const queryClient = useQueryClient();

    return useMutation({
        mutationFn: (request: AddOperationRequest) =>
            operationService.addOperation(request),

        onSuccess: async () => {
            await queryClient.invalidateQueries({
                queryKey: operationKeys.results(),
            });
        },
    });
}

export function useDeleteOperationResult() {
    const queryClient = useQueryClient();

    return useMutation({
        mutationFn: (request: DeleteOperationResultRequest) =>
            operationService.deleteOperationResult(request),
        onSuccess: async () => {
            await queryClient.invalidateQueries({
                queryKey: operationKeys.results(),
            });
        },
    });
}