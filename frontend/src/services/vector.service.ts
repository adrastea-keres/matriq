import {
    getVectorsResponseSchema,
    createVectorRequestSchema,
    type CreateVectorRequest,
    createVectorResponseSchema,
    deleteVectorRequestSchema,
    type DeleteVectorRequest,
} from "../schemas/vectorSchemas.ts";
import {throwIfResponseNotOk} from "../utils.ts";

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
        const validatedRequest = createVectorRequestSchema.parse(request);
        const response: Response = await fetch(`${API_URL}/vectors`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({
                name: validatedRequest.name,
                data: validatedRequest.data,
            }),
        });

        await throwIfResponseNotOk(response);

        const data: unknown = await response.json();
        return createVectorResponseSchema.parse(data);
    },



    async deleteVector(request: DeleteVectorRequest) {
        const validatedRequest = deleteVectorRequestSchema.parse(request);
        const response: Response = await fetch(`${API_URL}/vectors/${validatedRequest.vector_id}`, {
            method: "DELETE",
        });

        if (!response.ok) {
            throw new Error("Failed to delete dataset.");
        }
    },
}