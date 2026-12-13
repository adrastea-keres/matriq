import {
    getDatasetsResponseSchema,
    type UploadDatasetRequest,
    uploadDatasetResponseSchema,
    type UpdateDatasetVariableRequest,
    updateDatasetVariableResponseSchema,
    type DeleteDatasetRequest,
} from "../schemas/datasetSchemas.ts";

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
        const formData = new FormData();
        formData.append("dataset_file", request.dataset_file);
        formData.append("title", request.title);

        const response: Response = await fetch(`${API_URL}/datasets`, {
            method: "POST",
            body: formData,
        });

        if (!response.ok) {
            throw new Error("Failed to upload file.");
        }

        const data: unknown = await response.json();
        return uploadDatasetResponseSchema.parse(data);
    },



    async updateDatasetVariable(request: UpdateDatasetVariableRequest) {
        const response: Response = await fetch(`${API_URL}/datasets/${request.dataset_id}/variable/${request.variable_id}`, {
            method: "PATCH",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({
                type: request.type,
            }),
        });

        if (!response.ok) {
            throw new Error("Failed to update dataset variable.");
        }

        const data: unknown = await response.json();
        return updateDatasetVariableResponseSchema.parse(data);
    },



    async deleteDataset(request: DeleteDatasetRequest) {
        const response: Response = await fetch(`${API_URL}/datasets/${request.dataset_id}`, {
            method: "DELETE",
        });

        if (!response.ok) {
            throw new Error("Failed to delete dataset.");
        }
    },
}