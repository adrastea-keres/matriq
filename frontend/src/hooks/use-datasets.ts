import {useMutation, useQuery, useQueryClient} from "@tanstack/react-query";
import {useEffect} from "react";

import type {
    Dataset,
    DeleteDatasetRequest,
    UpdateDatasetVariableRequest,
    UploadDatasetRequest
} from "../schemas/datasetSchemas.ts";
import {datasetService} from "../services/dataset.service.ts";
import {useDatasetStore} from "../stores/datasetStore.ts";

export const datasetKeys = {
    all: ["datasets"] as const,

    lists: () => [...datasetKeys.all, "list"] as const,

    detail: (datasetId: string) =>
        [...datasetKeys.all, "detail", datasetId] as const,
};



export function useDatasets() {
    const query = useQuery({
        queryKey: datasetKeys.lists(),
        queryFn: datasetService.getDatasets,
    });

    const activeDatasetId= useDatasetStore(
        (state) => state.activeDatasetId,
    );

    const setActiveDatasetId= useDatasetStore(
        (state) => state.setActiveDatasetId,
    );

    useEffect(() => {
        if (
            activeDatasetId === null
            && query.data?.length
        ) setActiveDatasetId(query.data[0].dataset_id);
    }, [query.data, activeDatasetId, setActiveDatasetId]);

    const activeDataset: Dataset | null = query.data?.find(
        (dataset: Dataset) => dataset.dataset_id === activeDatasetId
    ) ?? null;

    return {
        ...query,
        activeDataset,
        activeDatasetId,
        setActiveDatasetId,
    }
}



export function useUploadDataset() {
    const queryClient = useQueryClient();

    return useMutation({
        mutationFn: (request: UploadDatasetRequest) =>
            datasetService.uploadDataset(request),

        onSuccess: async () => {
            await queryClient.invalidateQueries({
                queryKey: datasetKeys.all,
            })
        },
    });
}



export function useUpdateDatasetVariable() {
    const queryClient = useQueryClient();

    return useMutation({
        mutationFn: (request: UpdateDatasetVariableRequest) =>
            datasetService.updateDatasetVariable(request),

        onSuccess: async () => {
            await queryClient.invalidateQueries({
                queryKey: datasetKeys.all,
            })
        },
    });
}



export function useDeleteDataset() {
    const queryClient = useQueryClient();

    const activeDatasetId= useDatasetStore(
        (state) => state.activeDatasetId,
    );

    const setActiveDatasetId = useDatasetStore(
        (state) => state.setActiveDatasetId,
    );

    return useMutation({
        mutationFn: (request: DeleteDatasetRequest) =>
            datasetService.deleteDataset(request),

        onSuccess: async (_, request) => {
            if (activeDatasetId === request.dataset_id) {
                setActiveDatasetId(null);
            }

            await queryClient.invalidateQueries({
                queryKey: datasetKeys.all,
            })
        },
    });
}