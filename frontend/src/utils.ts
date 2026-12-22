type MathArray = number[] | number[][];

export function arrayToLatex(array: MathArray, precision?: number): string {
    const rows = Array.isArray(array[0])
        ? array as number[][]
        : (array as number[]).map(value => [value]);

    const body = rows
        .map(row =>
            row.map(value =>
                precision !== undefined
                    ? value.toFixed(precision)
                    : String(value)
            ).join(" & ")
        )
        .join(" \\\\ ");

    return `\\begin{bmatrix}${body}\\end{bmatrix}`;
}



export function toTitleCase(value: string): string {
    return value
        .replace(/([a-z0-9])([A-Z])/g, "$1 $2")
        .replace(/[_-]+/g, " ")
        .replace(/\b\w/g, (character) => character.toUpperCase());
}



export function getMinimumOperandCount(operand: {operand_min: number | null}): number {
    return Math.max(0, operand.operand_min ?? 0);
}



export class ApiResponseError extends Error {
    readonly status: number;
    readonly detail?: string;

    constructor(status: number, detail?: string) {
        super(`Request failed with status ${status}.`);
        this.name = "ApiResponseError";
        this.status = status;
        this.detail = detail;
    }
}



// Basically just tries to extract the error detail.
export async function throwIfResponseNotOk(response: Response): Promise<void> {
    if (response.ok) return;

    let detail: string | undefined;

    try {
        const body: unknown = await response.json();

        if (
            typeof body === "object"
            && body !== null
            && "detail" in body
            && typeof body.detail === "string"
            && body.detail.trim().length <= 240
        ) {
            detail = body.detail.trim();
        }
    } catch {
        // Some server errors have no JSON response body.
        // response.json() can throw errors, so just ignore it.
    }

    throw new ApiResponseError(response.status, detail);
}



export function getRequestErrorMessage(error: unknown, action: string): string {
    if (error instanceof TypeError) {
        return `Unable to reach the server while ${action}. Check your connection and try again.`;
    }

    if (error instanceof ApiResponseError) {
        if (error.status === 400 || error.status === 422) {
            return error.detail
                ?? `The server couldn't accept the submitted information while ${action}. Review the form and try again.`;
        }

        if (error.status === 401 || error.status === 403) {
            return `You aren't allowed to complete this request while ${action}.`;
        }

        if (error.status >= 500) {
            return `The server encountered a problem while ${action}. Please try again later.`;
        }

        return `The request couldn't be completed while ${action} (HTTP ${error.status}). Please try again.`;
    }

    return `Something unexpected prevented ${action}. Please try again.`;
}