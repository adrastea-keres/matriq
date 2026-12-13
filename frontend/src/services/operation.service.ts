import {
    getOperationDefinitionsResponseSchema,
    getOperationResultsResponseSchema,
    operationRequestSchema,
    operationResponseSchema,
    deleteOperationResultRequestSchema,
    type OperationRequest,
    type DeleteOperationResultRequest,
} from "../schemas/operationSchemas.ts";

const API_URL = import.meta.env.VITE_API_URL;

export const operationService = {
    async getOperationDefinitions() {
        const response: Response = await fetch(`${API_URL}/operations`);

        if (!response.ok) {
            throw new Error("Failed to fetch operation definitions.");
        }

        const data: unknown = await response.json();
        return getOperationDefinitionsResponseSchema.parse(data);
    },

    async getOperationResults() {
        const response: Response = await fetch(`${API_URL}/operations/results`);

        if (!response.ok) {
            throw new Error("Failed to fetch operation results.");
        }

        const data: unknown = await response.json();
        return getOperationResultsResponseSchema.parse(data);
    },

    async createOperation(request: OperationRequest) {
        console.log(request);
        const validatedRequest = operationRequestSchema.parse(request);
        const response: Response = await fetch(`${API_URL}/operations`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify(validatedRequest),
        });

        if (!response.ok) {
            const body = await response.json();
            console.error(response.status, body.detail);
            throw new Error(String(body.detail));
            // throw new Error("Failed to create operation.");
        }

        const data: unknown = await response.json();
        console.log(data);
        return operationResponseSchema.parse(data);
    },

    async deleteOperationResult(request: DeleteOperationResultRequest) {
        const validatedRequest = deleteOperationResultRequestSchema.parse(request);
        const response: Response = await fetch(
            `${API_URL}/operations/results/${validatedRequest.operation_result_id}`,
            {method: "DELETE"},
        );

        if (!response.ok) {
            throw new Error("Failed to delete operation result.");
        }
    },
}