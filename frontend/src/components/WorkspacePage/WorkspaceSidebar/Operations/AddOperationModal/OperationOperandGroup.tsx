import type {Dataset} from "../../../../../schemas/datasetSchemas.ts";
import type {Matrix} from "../../../../../schemas/matrixSchemas.ts";
import type {Vector} from "../../../../../schemas/vectorSchemas.ts";
import type {OperationDefinitionOperand} from "../../../../../schemas/operationSchemas.ts";
import {getMinimumOperandCount} from "../../../../../utils.ts";
import {
    getOperandInputType,
    getVisibleOperandCount,
} from "./operationFormUtils.ts";
import OperationOperandInput from "./OperationOperandInput.tsx";
import type {IInputSelectOption} from "./OperationInputSelect.tsx";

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
    const inputType = getOperandInputType(operand.type);

    if (inputType === null) {
        return <div className="input-group operation-operand-group">
            <span>Unsupported operand type: {operand.type}</span>
        </div>;
    }

    const minimum = getMinimumOperandCount(operand);
    const visibleCount = getVisibleOperandCount(operand, values);
    const variables = activeDataset?.metadata.variables ?? [];

    // Definition types use `_var`, while dataset metadata keeps the shorter variable type.
    const variableType = operand.type.toLowerCase().replace("_var", "");

    const options: IInputSelectOption<string>[] = inputType === "variable"
        ? variables
            .filter((variable) =>
                variableType === "any"
                || variable.type.toLowerCase() === variableType,
            )
            .map((variable) => ({value: variable.id, label: variable.name}))
        : inputType === "matrix"
            ? matrices.map((matrix) => ({
                value: matrix.matrix_id,
                label: matrix.name,
            }))
            : inputType === "vector"
                ? vectors.map((vector) => ({
                    value: vector.vector_id,
                    label: vector.name,
                }))
                : [];

    const emptyMessage = inputType === "variable"
        ? "No matching variables in the active dataset"
        : inputType === "matrix"
            ? areMatricesLoading ? "Loading matrices..." : "No matrices available"
            : inputType === "vector"
                ? areVectorsLoading ? "Loading vectors..." : "No vectors available"
                : "No options available";

    return <div className="input-group operation-operand-group">
        {Array.from({length: visibleCount}, (_, inputIndex) => {
            const isOptional = inputIndex >= minimum;

            // Scalar defaults are displayed and submitted until the user edits them.
            const value = values[inputIndex]
                ?? (inputType === "scalar" && operand.value_default !== null
                    ? String(operand.value_default)
                    : "");

            return <OperationOperandInput
                key={`${groupIndex}-${inputIndex}`}
                inputType={inputType}
                label={`${operand.label}${isOptional ? " (optional)" : ""}`}
                value={value}
                operand={operand}
                options={options}
                emptyMessage={emptyMessage}
                onChange={(nextValue, currentOperand) => onValueChange(
                    groupIndex,
                    inputIndex,
                    nextValue,
                    currentOperand,
                )}
            />;
        })}
    </div>;
}