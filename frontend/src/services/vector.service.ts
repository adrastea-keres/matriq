import {
    getVectorsResponseSchema,
    type CreateVectorRequest,
    createVectorResponseSchema,
    type DeleteVectorRequest,
} from "../schemas/vectorSchemas.ts";

const API_URL = import.meta.env.VITE_API_URL;

export const vectorService = {
    async getVectors() {
        const response: Response = await fetch(`${API_URL}/vectors`);

        if (!response.ok) {
            throw new Error("Failed to fetch vectors.");
        }

        const data: unknown = await response.json();
        return getVectorsResponseSchema.parse(data);
    },



    async createVector(request: CreateVectorRequest) {
        const response: Response = await fetch(`${API_URL}/vectors`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({
                name: request.name,
                data: request.data,
            }),
        });

        if (!response.ok) {
            throw new Error("Failed to create vector.");
        }

        const data: unknown = await response.json();
        return createVectorResponseSchema.parse(data);
    },



    async deleteVector(request: DeleteVectorRequest) {
        const response: Response = await fetch(`${API_URL}/vectors/${request.vector_id}`, {
            method: "DELETE",
        });

        if (!response.ok) {
            throw new Error("Failed to delete dataset.");
        }
    },
}