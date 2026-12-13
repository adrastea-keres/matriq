import "./Operations.css";

import {useState} from "react";
import {faPlus, faXmark} from "@fortawesome/free-solid-svg-icons";
import {FontAwesomeIcon} from "@fortawesome/react-fontawesome";

import {
    useDeleteOperationResult,
    useOperationResults,
} from "../../../../hooks/use-operations.ts";

import {Button} from "../../../utils/Button/Button.tsx";
import AddOperationModal from "./AddOperationModal/AddOperationModal.tsx";

function formatOperationIdentifier(identifier: string) {
    return identifier
        .split(/[_-]+/)
        .filter(Boolean)
        .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
        .join(" ");
}

export default function Operations() {
    const [isModalOpen, setIsModalOpen] = useState(false);
    const {
        data: operationResults,
        isLoading,
        error,
    } = useOperationResults();
    const deleteOperationResultMutation = useDeleteOperationResult();

    function handleDelete(operationResultId: string) {
        deleteOperationResultMutation.mutate({
            operation_result_id: operationResultId,
        });
    }

    return <>
        <section className="workspace-sidebar-section operations">
            <header className="section-header">
                <div className="section-header-details">
                    <h1>Operations</h1>
                    <span className="section-header-count">
                        {operationResults?.length ?? "0"}
                    </span>
                </div>

                <Button
                    className="section-action"
                    onClick={() => setIsModalOpen(true)}
                >
                    <FontAwesomeIcon icon={faPlus} />
                </Button>
            </header>

            <main className="section-body">
                {isLoading ? (
                    <div className="no-content">
                        <h1>Loading operations...</h1>
                        <p>Currently snooping around the backend...</p>
                    </div>
                ) : error ? (
                    <div className="no-content">
                        <h1>Something went wrong :(</h1>
                        <p>{error.message}</p>
                    </div>
                ) : !operationResults || operationResults.length === 0 ? (
                    <div className="no-content">
                        <h1>No operations found</h1>
                        <p>Please create an operation first.</p>
                    </div>
                ) : (
                    operationResults.map((operationResult) => (
                        <div
                            key={operationResult.operation_result_id}
                            className="operation-result"
                        >
                            <button
                                type="button"
                                className="operation-result-delete button-base"
                                onClick={() => handleDelete(operationResult.operation_result_id)}
                            >
                                <FontAwesomeIcon icon={faXmark} />
                            </button>

                            <div className="operation-result-body">
                                <h1 className="operation-result-details-top">
                                    <span className="operation-result-name">
                                        {operationResult.name}
                                    </span>

                                    <span className="operation-result-domain badge badge-primary-s1">
                                        {formatOperationIdentifier(operationResult.domain)}
                                    </span>

                                    <span className="operation-result-category badge badge-primary-s1">
                                        {formatOperationIdentifier(operationResult.category)}
                                    </span>

                                    <span className="operation-result-count badge badge-primary-s1">
                                        {operationResult.result_items.length} result{operationResult.result_items.length === 1 ? "" : "s"}
                                    </span>
                                </h1>

                                <div className="operation-result-details-bottom">
                                    {formatOperationIdentifier(operationResult.operation_id)}
                                    {operationResult.operand_names.length > 0
                                        ? ` • ${operationResult.operand_names.join(", ")}`
                                        : ""}
                                </div>
                            </div>
                        </div>
                    ))
                )}
            </main>
        </section>

        {isModalOpen && (
            <AddOperationModal onClose={() => setIsModalOpen(false)} />
        )}
    </>
}
