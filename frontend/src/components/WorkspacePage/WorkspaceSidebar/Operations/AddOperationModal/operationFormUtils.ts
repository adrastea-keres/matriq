import type {
    OperationDefinitionOperand,
    OperationRequest,
    OperationRequestOperand,
} from "../../../../../schemas/operationSchemas.ts";
import type {
    OperationCategoryType,
    OperationDomainType,
} from "../../../../../stores/workspaceSidebarStore.ts";
import {getMinimumOperandCount} from "../../../../../utils.ts";

export type OperandInputType = "variable" | "vector" | "matrix" | "scalar";

interface IBuildOperationRequest {
    name: string;
    description: string;
    domain: OperationDomainType;
    category: OperationCategoryType;
    definition: {
        operation_id: string;
        operands: OperationDefinitionOperand[];
    };
    operandValues: Record<number, string[]>;
    activeDatasetId: string | null;
}

type OperationRequestBuildResult
    = {request: OperationRequest; error: null}
    | {request: null; error: string};

export function getOperandInputType(type: string): OperandInputType | null {
    switch (type.toLowerCase()) {
    case "any_var":
    case "identifier_var":
    case "numerical_var":
    case "categorical_var":
        return "variable";
    case "vector":
        return "vector";
    case "matrix":
        return "matrix";
    case "scalar":
        return "scalar";
    default:
        return null;
    }
}

export function createInitialOperandValues(
    operands: OperationDefinitionOperand[],
): Record<number, string[]> {
    return Object.fromEntries(operands.map((operand, index) => {
        const defaultValue = getOperandInputType(operand.type) === "scalar"
            && operand.value_default !== null
            ? String(operand.value_default)
            : "";

        return [
            index,
            Array.from(
                {length: getMinimumOperandCount(operand)},
                () => defaultValue,
            ),
        ];
    }));
}

export function getVisibleOperandCount(
    operand: OperationDefinitionOperand,
    values: string[],
): number {
    const minimum = getMinimumOperandCount(operand);
    const maximum = operand.operand_max === null
        ? Number.POSITIVE_INFINITY
        : Math.max(minimum, operand.operand_max);
    const requiredValuesComplete = values
        .slice(0, minimum)
        .every((value) => value?.trim().length > 0);

    if (!requiredValuesComplete) {
        return minimum;
    }

    // Reveal one extra optional slot at a time, only after the previous optional slot is filled.
    let completedOptionalCount = 0;
    while (
        values[minimum + completedOptionalCount]?.trim().length > 0
        && minimum + completedOptionalCount < maximum
    ) {
        completedOptionalCount += 1;
    }

    return Math.min(maximum, minimum + completedOptionalCount + 1);
}

export function buildOperationRequest({
    name,
    description,
    domain,
    category,
    definition,
    operandValues,
    activeDatasetId,
}: IBuildOperationRequest): OperationRequestBuildResult {
    const operands: OperationRequestOperand[] = [];

    for (const [groupIndex, operand] of definition.operands.entries()) {
        const inputType = getOperandInputType(operand.type);

        if (inputType === null) {
            return {
                request: null,
                error: `This operation requires an unsupported input type (${operand.type}).`,
            };
        }

        const minimum = getMinimumOperandCount(operand);
        const values = operandValues[groupIndex]
            ?? createInitialOperandValues([operand])[0];
        const visibleCount = getVisibleOperandCount(operand, values);

        for (let inputIndex = 0; inputIndex < visibleCount; inputIndex += 1) {
            const rawValue = values[inputIndex]
                ?? (inputType === "scalar" && operand.value_default !== null
                    ? String(operand.value_default)
                    : "");
            const isRequired = inputIndex < minimum;

            if (rawValue.trim().length === 0) {
                if (isRequired) {
                    return {request: null, error: `Choose a value for ${operand.label}.`};
                }
                continue;
            }

            if (inputType === "scalar") {
                const scalarValue = Number(rawValue);
                const isExclusive = operand.value_exclusive === true;

                if (!Number.isFinite(scalarValue)) {
                    return {request: null, error: `Enter a number for ${operand.label}.`};
                }

                if (
                    operand.value_min !== null
                    && (isExclusive
                        ? scalarValue <= operand.value_min
                        : scalarValue < operand.value_min)
                ) {
                    const relation = isExclusive ? "greater than" : "at least";
                    return {
                        request: null,
                        error: `${operand.label} must be ${relation} ${operand.value_min}.`,
                    };
                }

                if (
                    operand.value_max !== null
                    && (isExclusive
                        ? scalarValue >= operand.value_max
                        : scalarValue > operand.value_max)
                ) {
                    const relation = isExclusive ? "less than" : "at most";
                    return {
                        request: null,
                        error: `${operand.label} must be ${relation} ${operand.value_max}.`,
                    };
                }

                operands.push({type: "scalar", value: scalarValue});
                continue;
            }

            if (inputType === "variable") {
                if (!activeDatasetId) {
                    return {
                        request: null,
                        error: "Choose an active dataset before selecting variable inputs.",
                    };
                }

                // Variable UUIDs are scoped by the active dataset in the API request.
                operands.push({
                    type: "variable",
                    value: rawValue,
                    dataset_id: activeDatasetId,
                });
                continue;
            }

            operands.push({type: inputType, value: rawValue});
        }
    }

    return {
        request: {
            name,
            description,
            domain,
            category,
            operation_id: definition.operation_id,
            operands,
        },
        error: null,
    };
}