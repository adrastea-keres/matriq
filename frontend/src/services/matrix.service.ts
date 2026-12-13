import {
    getMatricesResponseSchema,
    type CreateMatrixRequest,
    createMatrixResponseSchema,
    type DeleteMatrixRequest,
} from "../schemas/matrixSchemas.ts";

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
        console.log(request);

        const response: Response = await fetch(`${API_URL}/matrices`, {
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
            throw new Error("Failed to create matrix.");
        }

        const data: unknown = await response.json();
        return createMatrixResponseSchema.parse(data);
    },



    async deleteMatrix(request: DeleteMatrixRequest) {
        const response: Response = await fetch(`${API_URL}/matrices/${request.matrix_id}`, {
            method: "DELETE",
        });

        if (!response.ok) {
            throw new Error("Failed to delete dataset.");
        }
    },
}