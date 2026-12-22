import "./OperationsSection.css";

import {useEffect} from "react";
import {faPlus} from "@fortawesome/free-solid-svg-icons";
import {FontAwesomeIcon} from "@fortawesome/react-fontawesome";

import {
    useDeleteOperationResult,
    useOperationResults,
} from "../../../../hooks/use-operations.ts";

import {Button} from "../../../utils/Button/Button.tsx";
import {Badge} from "../../../utils/Badge/Badge.tsx";
import SidebarListState from "../../../utils/SidebarListState/SidebarListState.tsx";
import AddOperationModal from "./AddOperationModal/AddOperationModal.tsx";
import {toTitleCase} from "../../../../utils.ts";
import {uiModalIds, useUIStore} from "../../../../stores/uiStore.ts";
import ResourceRow from "../components/ResourceRow/ResourceRow.tsx";
import WorkspaceSidebarSection from "../components/WorkspaceSidebarSection/WorkspaceSidebarSection.tsx";
import {useDatasets} from "../../../../hooks/use-datasets.ts";
import {useVectors} from "../../../../hooks/use-vectors.ts";
import {useMatrices} from "../../../../hooks/use-matrices.ts";

export default function OperationsSection() {
    // State management logic for the "Add Operation" modal.
    const isModalOpen = useUIStore(
        (state) => state.openModals[uiModalIds.addOperation] ?? false,
    );
    const setModalOpen = useUIStore((state) => state.setModalOpen);

    useEffect(() => () => {
        setModalOpen(uiModalIds.addOperation, false);
    }, [setModalOpen]);


    // Used to display a summarized list of operations.
    const {
        data: operations,
        isLoading,
        error,
    } = useOperationResults(); // Operation is 1:1 correspondence with an operation result.


    // Deletion logic for operations.
    const deleteOperationResultMutation = useDeleteOperationResult();

    function handleDelete(operationResultId: string) {
        deleteOperationResultMutation.mutate({
            operation_result_id: operationResultId,
        });
    }


    // Used to disable the "Add Operation" action if they don't exist.
    const {activeDataset} = useDatasets();
    const {data: vectors} = useVectors();
    const {data: matrices} = useMatrices();
    const variables = activeDataset?.metadata.variables ?? [];




    return <>
        <WorkspaceSidebarSection
            className="operations"
            title="Operations"
            count={operations?.length ?? 0}
            action={
                <Button
                    className="section-action"
                    title="Add operation"
                    disabled={
                        (!activeDataset || variables.length === 0)
                        && vectors?.length === 0
                        && matrices?.length === 0
                    }
                    onClick={() => setModalOpen(
                        uiModalIds.addOperation,
                        true
                    )}
                >
                    <FontAwesomeIcon icon={faPlus} />
                </Button>
            }
        >
            <SidebarListState
                isLoading={isLoading}
                error={error}
                isEmpty={!operations || operations.length === 0}

                loadingTitle="Loading operations..."
                loadingDescription="Currently snooping around the backend..."

                emptyTitle="No operations found"
                emptyDescription="Please create an operation first."
            >
                {operations?.map((operation) => (
                    <ResourceRow
                        key={operation.operation_result_id}
                        className="operation"
                        bodyClassName="operation-body"
                        onDelete={() => handleDelete(operation.operation_result_id)}
                    >
                        <h1 className="operation-details-top">
                            <span className="operation-name">{operation.name}</span>

                            <Badge className="operation-domain" variant="primary-s1">
                                {toTitleCase(operation.domain)}
                            </Badge>

                            <Badge className="operation-category" variant="primary-s1">
                                {toTitleCase(operation.category)}
                            </Badge>

                            <Badge className="operation-count" variant="primary-s1">
                                {operation.result_items.length} result{
                                    operation.result_items.length === 1
                                        ? ""
                                        : "s"
                                }
                            </Badge>
                        </h1>

                        <div className="operation-details-bottom">
                            {toTitleCase(operation.operation_id)}
                            {
                                operation.operand_names.length > 0
                                    ? ` • ${operation.operand_names.join(", ")}`
                                    : ""
                            }
                        </div>
                    </ResourceRow>
                ))}
            </SidebarListState>
        </WorkspaceSidebarSection>

        {isModalOpen && (
            <AddOperationModal
                onClose={() => setModalOpen(
                    uiModalIds.addOperation,
                    false
                )}
            />
        )}
    </>
}
