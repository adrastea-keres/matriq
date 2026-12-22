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


// The backend uses different kinds of input types:
    // The one with multiple variable types are
    // used by the operand definitions themselves,
    // represented in the backend as OperandType.
    // The reason why it differentiates different
    // variable types is that an operation might
    // only specifically accept one type variable.

    // The one with one variable type is used for
    // constructing the OperationRequest sent to the backend,
    // represented in the backend as OperationRequestOperandType.
export function getOperandType(type: string): OperandInputType | null {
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



// Creates the initial input values for every
// operand in an operation based on its definition.
export function createInitialOperandValues(
    operands: OperationDefinitionOperand[],
): Record<number, string[]> {

    // Basically just loop through all operands,
    // then convert the resulting [key, value]
    // array into a key: value pair.
    return Object.fromEntries(operands.map((operand, index) => {

        // Get the default value if there's one specified.
        // Default to a string otherwise because... HTML.
        const defaultValue = getOperandType(operand.type) === "scalar"
            && operand.value_default !== null
            ? String(operand.value_default)
            : "";

        // Some operands can have a specified operand_min,
        // which are immediately displayed in the UI,
        // so we'll also have to prefill them.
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

    // If it's null, then there is no upper limit,
    // otherwise, it's at least the minimum.
    const maximum = operand.operand_max === null
        ? Number.POSITIVE_INFINITY
        : Math.max(minimum, operand.operand_max);

    // Checks if the specified required/minimum values
    // have already been prefilled with default values.
    const requiredValuesComplete = values
        .slice(0, minimum)
        .every((value) => value?.trim().length > 0);

    // If not, then the user has to fill those first.
    if (!requiredValuesComplete) return minimum;

    // Reveal one extra optional slot at a time, only
    // after the previous optional slot is filled.
    // I'm not actually sure if the backend is actually
    // structured to even allow prefilling optional fields,
    // but I'm pretty sure it isn't, so this is useless.
    let completedOptionalCount = 0;

    while (
        values[minimum + completedOptionalCount]?.trim().length > 0
        && minimum + completedOptionalCount < maximum
    ) {
        completedOptionalCount += 1;
    }

    // The +1 is there for an additional empty optional field.
    // Enforce that the no. of visible fields never exceeds
    // the maximum allowed operand count, even if the backend
    // states otherwise, but that scenario is rarer than a donkey
    // travelling to Quezon City just to eat my sandwich.
    return Math.min(maximum, minimum + completedOptionalCount + 1);
}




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

type AddOperationRequestBuildResult
    = {
        request: OperationRequest;
        error: null;
    }
    | {
        request: null;
        error: string;
    };

export function buildAddOperationRequest({
    name,
    description,
    domain,
    category,
    definition,
    operandValues,
    activeDatasetId,
}: IBuildOperationRequest): AddOperationRequestBuildResult {
    const operands: OperationRequestOperand[] = [];

    for (const [groupIndex, operand] of definition.operands.entries()) {
        const inputType = getOperandType(operand.type);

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

            // Weird stuff here: if a field was prefilled with a default value
            // but the user explicitly deletes it, it just fills it back lmao.
            const rawValue = values[inputIndex]
                ?? (inputType === "scalar" && operand.value_default !== null
                    ? String(operand.value_default)
                    : "");

            const isRequired = inputIndex < minimum;

            if (rawValue.trim().length === 0) {
                if (isRequired) {
                    return {
                        request: null,
                        error: `Choose a value for ${operand.label}.`,
                    };
                }

                continue;
            }

            if (inputType === "scalar") {
                const scalarValue = Number(rawValue);
                const isExclusive = operand.value_exclusive === true;

                // Just a bunch of boundary checking code.
                if (!Number.isFinite(scalarValue)) {
                    return {
                        request: null,
                        error: `Enter a number for ${operand.label}.`,
                    };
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

                operands.push({
                    type: "scalar",
                    value: scalarValue,
                });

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

            // For matrices and vectors, we don't need to check anything.
            operands.push({
                type: inputType,
                value: rawValue
            });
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