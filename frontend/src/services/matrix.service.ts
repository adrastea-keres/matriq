import {
    getMatricesResponseSchema,
    createMatrixRequestSchema,
    type CreateMatrixRequest,
    createMatrixResponseSchema,
    deleteMatrixRequestSchema,
    type DeleteMatrixRequest,
} from "../schemas/matrixSchemas.ts";
import {throwIfResponseNotOk} from "../utils.ts";

const API_URL = import.meta.env.VITE_API_URL;

export const matrixService = {
    async getMatrices() {
        const response: Response = await fetch(`${API_URL}/matrices`);

        if (!response.ok) {
            throw new Error("Failed to fetch matrices.");
        }

        const data: unknown = await response.json();
        return getMatricesResponseSchema.parse(data);
    },



    async createMatrix(request: CreateMatrixRequest) {
        const validatedRequest = createMatrixRequestSchema.parse(request);

        const response: Response = await fetch(`${API_URL}/matrices`, {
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
        return createMatrixResponseSchema.parse(data);
    },



    async deleteMatrix(request: DeleteMatrixRequest) {
        const validatedRequest = deleteMatrixRequestSchema.parse(request);
        const response: Response = await fetch(`${API_URL}/matrices/${validatedRequest.matrix_id}`, {
            method: "DELETE",
        });

        if (!response.ok) {
            throw new Error("Failed to delete dataset.");
        }
    },
}