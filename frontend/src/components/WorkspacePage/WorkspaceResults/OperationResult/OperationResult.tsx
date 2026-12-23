import "./OperationResult.css";
import type {OperationResult} from "../../../../schemas/operationSchemas.ts";
import OperationResultItem from "../OperationResultItem/OperationResultItem.tsx";
import {toTitleCase} from "../../../../utils.ts";
import {Badge} from "../../../utils/Badge/Badge.tsx";
import {faXmark} from "@fortawesome/free-solid-svg-icons";
import {FontAwesomeIcon} from "@fortawesome/react-fontawesome";
import {useDeleteOperationResult} from "../../../../hooks/use-operations.ts";

interface IOperationResult {
    operationResult: OperationResult;
}

export default function OperationResult({operationResult}: IOperationResult) {
    // Operation result deletion logic
    const deleteOperationResultMutation = useDeleteOperationResult();

    function handleDelete(operationResultId: string) {
        deleteOperationResultMutation.mutate({
            operation_result_id: operationResultId,
        });
    }



    return <div className="operation-result">
        <button
            className="operation-result-delete button-base"
            onClick={() => handleDelete(operationResult.operation_result_id)}
        >
            <FontAwesomeIcon icon={faXmark} />
        </button>

        <header className="operation-result-header">
            <span className="operation-result-operation">
                <Badge className="operation-result-operation-name" variant="accent">
                    <span className="circle" />
                    <span>
                        {toTitleCase(operationResult.operation_name)}
                    </span>
                </Badge>

                <Badge className="operation-result-domain" variant="primary-s1">
                    {toTitleCase(operationResult.domain)}
                </Badge>

                <Badge className="operation-result-category" variant="primary-s1">
                    {toTitleCase(operationResult.category)}
                </Badge>
            </span>

            <span className="operation-result-name">
                {operationResult.name}
            </span>

            <span className="operation-result-description">
                {operationResult.description}
            </span>

            <span className="operation-result-operands">
                Operands: {
                    operationResult.operand_names.length > 0
                        ? `${operationResult.operand_names.join(", ")}`
                        : ""
                }
            </span>

            {operationResult.filters_applied.length > 0 && (
                <span className="operation-result-filters-applied">
                    Filters applied: {
                        operationResult.filters_applied.join(" ,")
                    }
                </span>
            )}
        </header>

        <div className="operation-result-items">
            {operationResult.result_items.map((resultItem) => (
                <OperationResultItem
                    key={resultItem.operation_result_item_id}
                    resultItem={resultItem}
                />
            ))}
        </div>
    </div>
}