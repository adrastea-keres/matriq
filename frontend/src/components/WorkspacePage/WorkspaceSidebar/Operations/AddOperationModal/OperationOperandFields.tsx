// noinspection HighComplexityLevel

import type {Dataset} from "../../../../../schemas/datasetSchemas.ts";
import type {Matrix} from "../../../../../schemas/matrixSchemas.ts";
import type {Vector} from "../../../../../schemas/vectorSchemas.ts";
import type {OperationDefinitionOperand} from "../../../../../schemas/operationSchemas.ts";

import OperationInputSelect from "./OperationInputSelect.tsx";
import type {IInputSelectOption} from "./OperationInputSelect.tsx";
import {
    getOperandInputType,
    getVisibleOperandCount,
} from "./operationFormUtils.ts";

interface IOperationOperandFields {
    operands: OperationDefinitionOperand[];
    operandValues: Record<number, string[]>;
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

function getMinimumOperandCount(operand: OperationDefinitionOperand): number {
    return Math.max(0, operand.operand_min ?? 0);
}

export default function OperationOperandFields({
    operands,
    operandValues,
    activeDataset,
    matrices,
    vectors,
    areMatricesLoading,
    areVectorsLoading,
    onValueChange,
}: IOperationOperandFields) {
    return <div className="operation-operand-list">
        {operands.map((operand, groupIndex) => {
            const inputType = getOperandInputType(operand.type);
            const minimum = getMinimumOperandCount(operand);
            const values = operandValues[groupIndex] ?? [];
            const visibleCount = getVisibleOperandCount(operand, values);

            const variables = activeDataset?.metadata.variables ?? [];

            // Operand definition names carry the `_var` suffix, but dataset variable types do not.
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

            return <div
                className="input-group operation-operand-group"
                key={`${operand.label}-${groupIndex}`}
            >
                {inputType === null ? (
                    <span>Unsupported operand type: {operand.type}</span>
                ) : Array.from({length: visibleCount}, (_, inputIndex) => {
                    const isOptional = inputIndex >= minimum;

                    // Scalar defaults are visible before the user edits them and are also submitted.
                    const value = values[inputIndex]
                        ?? (inputType === "scalar" && operand.value_default !== null
                            ? String(operand.value_default)
                            : "");

                    const label = `${operand.label}${isOptional ? " (optional)" : ""}`;

                    return <div
                        className="input-item"
                        key={`${groupIndex}-${inputIndex}`}
                    >
                        <label>{label}</label>
                        {inputType === "scalar" ? (
                            <input
                                className="input-textbox"
                                type="number"
                                step="any"
                                placeholder="Enter number"
                                min={operand.value_min ?? undefined}
                                max={operand.value_max ?? undefined}
                                value={value}
                                onChange={(event) => onValueChange(
                                    groupIndex,
                                    inputIndex,
                                    event.target.value,
                                    operand,
                                )}
                            />
                        ) : (
                            <OperationInputSelect
                                options={options}
                                value={value || null}
                                placeholder={`Select ${operand.label.toLowerCase()}`}
                                emptyMessage={emptyMessage}
                                onSelect={(selectedValue) => onValueChange(
                                    groupIndex,
                                    inputIndex,
                                    selectedValue,
                                    operand,
                                )}
                            />
                        )}
                    </div>;
                })}
            </div>;
        })}
    </div>;
}