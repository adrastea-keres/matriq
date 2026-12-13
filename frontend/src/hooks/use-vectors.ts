import {useMutation, useQuery, useQueryClient} from "@tanstack/react-query";

import type {
    CreateVectorRequest,
    DeleteVectorRequest,
} from "../schemas/vectorSchemas.ts";
import {vectorService} from "../services/vector.service.ts";

export const vectorKeys = {
    all: ["vectors"] as const,

    lists: () => [...vectorKeys.all, "list"] as const,

    detail: (vectorId: string) =>
        [...vectorKeys.all, "detail", vectorId] as const,
};



export function useVectors() {
    return useQuery({
        queryKey: vectorKeys.lists(),
        queryFn: vectorService.getVectors,
    });
}



export function useCreateVector() {
    const queryClient = useQueryClient();

    return useMutation({
        mutationFn: (request: CreateVectorRequest) =>
            vectorService.createVector(request),

        onSuccess: async () => {
            await queryClient.invalidateQueries({
                queryKey: vectorKeys.all,
            })
        },
    });
}



export function useDeleteVector() {
    const queryClient = useQueryClient();

    return useMutation({
        mutationFn: (request: DeleteVectorRequest) =>
            vectorService.deleteVector(request),

        onSuccess: async () => {
            await queryClient.invalidateQueries({
                queryKey: vectorKeys.all,
            })
        },
    });
}