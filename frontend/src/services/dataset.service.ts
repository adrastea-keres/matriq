import {
    getDatasetsResponseSchema,
    uploadDatasetRequestSchema,
    type UploadDatasetRequest,
    uploadDatasetResponseSchema,
    updateDatasetVariableRequestSchema,
    type UpdateDatasetVariableRequest,
    updateDatasetVariableResponseSchema,
    deleteDatasetRequestSchema,
    type DeleteDatasetRequest,
} from "../schemas/datasetSchemas.ts";
import {throwIfResponseNotOk} from "../utils.ts";

const API_URL = import.meta.env.VITE_API_URL;

export const datasetService = {
    async getDatasets() {
        const response: Response = await fetch(`${API_URL}/datasets`);

        if (!response.ok) {
            throw new Error("Failed to fetch datasets.");
        }

        const data: unknown = await response.json();
        return getDatasetsResponseSchema.parse(data);
    },



    async uploadDataset(request: UploadDatasetRequest) {
        const validatedRequest = uploadDatasetRequestSchema.parse(request);
        const formData = new FormData();
        formData.append("dataset_file", validatedRequest.dataset_file);
        formData.append("title", validatedRequest.title);

        const response: Response = await fetch(`${API_URL}/datasets`, {
            method: "POST",
            body: formData,
        });

        await throwIfResponseNotOk(response);

        const data: unknown = await response.json();
        return uploadDatasetResponseSchema.parse(data);
    },



    async updateDatasetVariable(request: UpdateDatasetVariableRequest) {
        const validatedRequest = updateDatasetVariableRequestSchema.parse(request);
        const response: Response = await fetch(`${API_URL}/datasets/${validatedRequest.dataset_id}/variable/${validatedRequest.variable_id}`, {
            method: "PATCH",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({
                type: validatedRequest.type,
            }),
        });

        if (!response.ok) {
            throw new Error("Failed to update dataset variable.");
        }

        const data: unknown = await response.json();
        return updateDatasetVariableResponseSchema.parse(data);
    },



    async deleteDataset(request: DeleteDatasetRequest) {
        const validatedRequest = deleteDatasetRequestSchema.parse(request);
        const response: Response = await fetch(`${API_URL}/datasets/${validatedRequest.dataset_id}`, {
            method: "DELETE",
        });

        if (!response.ok) {
            throw new Error("Failed to delete dataset.");
        }
    },
}