import type {OperationDefinitionOperand} from "../../../../../schemas/operationSchemas.ts";
import type {Dataset} from "../../../../../schemas/datasetSchemas.ts";
import type {Matrix} from "../../../../../schemas/matrixSchemas.ts";
import type {Vector} from "../../../../../schemas/vectorSchemas.ts";
import OperationOperandGroup from "./OperationOperandGroup.tsx";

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
        {operands.map((operand, groupIndex) => (
            <OperationOperandGroup
                key={`${operand.label}-${groupIndex}`}
                operand={operand}
                groupIndex={groupIndex}
                values={operandValues[groupIndex] ?? []}
                activeDataset={activeDataset}
                matrices={matrices}
                vectors={vectors}
                areMatricesLoading={areMatricesLoading}
                areVectorsLoading={areVectorsLoading}
                onValueChange={onValueChange}
            />
        ))}
    </div>;
}