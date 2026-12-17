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