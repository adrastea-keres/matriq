import type {Dataset} from "../../../../../schemas/datasetSchemas.ts";
import type {Matrix} from "../../../../../schemas/matrixSchemas.ts";
import type {Vector} from "../../../../../schemas/vectorSchemas.ts";
import type {OperationDefinitionOperand} from "../../../../../schemas/operationSchemas.ts";
import {getMinimumOperandCount} from "../../../../../utils.ts";
import {
    getOperandType,
    getVisibleOperandCount,
} from "./operationFormUtils.ts";
import OperationOperandInput from "./OperationOperandInput.tsx";
import type {IInputSelectOption} from "./OperationDropdown.tsx";

interface IOperationOperandGroup {
    operand: OperationDefinitionOperand;
    groupIndex: number;
    values: string[];

    activeDataset: Dataset | null;
    matrices: Matrix[];
    vectors: Vector[];

    areMatricesLoading: boolean;
    areVectorsLoading: boolean;
    onValueChange: (
        groupIndex: number,
        inputIndex: number,
        value: string,
        operand: OperationDefinitionOperand,
    ) => void;
}

export default function OperationOperandGroup({
    operand,
    groupIndex,
    values,

    activeDataset,
    matrices,
    vectors,

    areMatricesLoading,
    areVectorsLoading,
    onValueChange,
}: IOperationOperandGroup) {
    // Used to decide which options to display.
    const operandGroupType = getOperandType(operand.type);

    if (operandGroupType === null) {
        return <div className="input-group operation-operand-group">
            <span>Unsupported operand type: {operand.type}</span>
        </div>;
    }

    const minimum = getMinimumOperandCount(operand);
    const visibleCount = getVisibleOperandCount(operand, values);

    const variables = activeDataset?.metadata.variables ?? [];

    // Definition types use `_var`, while dataset
    // variable metadata keeps the shorter type.
    const variableType
        = operand.type
        .toLowerCase()
        .replace("_var", "");

    const dropdownOptions: IInputSelectOption<string>[] = operandGroupType === "variable"
        ? variables
            // Filter the variables by type
            // according to the variableType.
            .filter((variable) =>
                variableType === "any"
                || variable.type.toLowerCase() === variableType,
            )
            .map((variable) => ({
                value: variable.id,
                label: variable.name,
            }))

        : operandGroupType === "matrix"
            ? matrices.map((matrix) => ({
                value: matrix.matrix_id,
                label: matrix.name,
            }))

            : operandGroupType === "vector"
                ? vectors.map((vector) => ({
                    value: vector.vector_id,
                    label: vector.name,
                }))
                : [];



    const emptyMessage =
        operandGroupType === "variable"
            ? "No matching variables in the active dataset"
            : operandGroupType === "matrix"
                ? (areMatricesLoading ? "Loading matrices..." : "No matrices available")
                : operandGroupType === "vector"
                    ? (areVectorsLoading ? "Loading vectors..." : "No vectors available")
                    : "No options available";



    return <div className="input-group operation-operand-group">

        {Array.from({
            // Basically just create visibleCount many operand fields.
            length: visibleCount,
        }, (_, inputIndex) => {
            // Just used for the label.
            const isOptional = inputIndex >= minimum;

            // Use the current value unless it's empty.
            // Scalar defaults are displayed and
            // submitted until the user edits them.
            const value = values[inputIndex]
                ?? (operandGroupType === "scalar" && operand.value_default !== null
                    ? String(operand.value_default)
                    : "");

            return <OperationOperandInput
                key={`${groupIndex}-${inputIndex}`}

                inputType={operandGroupType}
                label={`${operand.label}${isOptional ? " (optional)" : ""}`}
                value={value}

                operand={operand}
                dropdownOptions={dropdownOptions}

                emptyMessage={emptyMessage}
                onChange={(updatedValue, currentOperand) => onValueChange(
                    groupIndex,
                    inputIndex,
                    updatedValue,
                    currentOperand,
                )}
            />;
        })}

    </div>;
}