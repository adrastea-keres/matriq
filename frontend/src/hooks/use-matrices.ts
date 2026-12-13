import {useMutation, useQuery, useQueryClient} from "@tanstack/react-query";

import type {
    CreateMatrixRequest,
    DeleteMatrixRequest,
} from "../schemas/matrixSchemas.ts";
import {matrixService} from "../services/matrix.service.ts";

export const matrixKeys = {
    all: ["matrices"] as const,

    lists: () => [...matrixKeys.all, "list"] as const,

    detail: (matrixId: string) =>
        [...matrixKeys.all, "detail", matrixId] as const,
};



export function useMatrices() {
    return useQuery({
        queryKey: matrixKeys.lists(),
        queryFn: matrixService.getMatrices,
    });
}



export function useCreateMatrix() {
    const queryClient = useQueryClient();

    return useMutation({
        mutationFn: (request: CreateMatrixRequest) =>
            matrixService.createMatrix(request),

        onSuccess: async () => {
            await queryClient.invalidateQueries({
                queryKey: matrixKeys.all,
            })
        },
    });
}



export function useDeleteMatrix() {
    const queryClient = useQueryClient();

    return useMutation({
        mutationFn: (request: DeleteMatrixRequest) =>
            matrixService.deleteMatrix(request),

        onSuccess: async () => {
            await queryClient.invalidateQueries({
                queryKey: matrixKeys.all,
            })
        },
    });
}