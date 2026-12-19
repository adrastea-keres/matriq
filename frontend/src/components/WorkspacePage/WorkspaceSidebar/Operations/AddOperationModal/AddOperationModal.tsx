import "./AddOperationModal.css";

import {useState} from "react";
import type {FormEvent} from "react";
import {faCircleExclamation, faCirclePlus} from "@fortawesome/free-solid-svg-icons";

import {useCreateOperation, useOperationDefinitions} from "../../../../../hooks/use-operations.ts";
import {useDatasets} from "../../../../../hooks/use-datasets.ts";
import {useMatrices} from "../../../../../hooks/use-matrices.ts";
import {useVectors} from "../../../../../hooks/use-vectors.ts";
import type {OperationDefinitionOperand} from "../../../../../schemas/operationSchemas.ts";
import {
    useWorkspaceSidebarStore,
} from "../../../../../stores/workspaceSidebarStore.ts";
import type {
    OperationDomainType,
} from "../../../../../stores/workspaceSidebarStore.ts";

import Modal from "../../../../utils/Modal/Modal.tsx";
import {Form, FormSubmit} from "../../../../utils/Form/Form.tsx";
import Banner from "../../../../utils/Banner/Banner.tsx";
import OperationDomainSelect from "./OperationDomainSelect.tsx";
import OperationMetadataFields from "./OperationMetadataFields.tsx";
import OperationOperandFields from "./OperationOperandFields.tsx";
import {operationCategories} from "./operationCategories.ts";
import {
    buildOperationRequest,
    createInitialOperandValues,
} from "./operationFormUtils.ts";
import {getRequestErrorMessage} from "../../../../../utils.ts";
import {FontAwesomeIcon} from "@fortawesome/react-fontawesome";

interface IAddOperationModal {
    onClose: () => void;
}

export default function AddOperationModal({onClose}: IAddOperationModal) {
    const {
        data: operationDefinitions,
        isLoading,
        error,
    } = useOperationDefinitions();
    const {activeDataset, activeDatasetId} = useDatasets();
    const {data: matrices, isLoading: areMatricesLoading} = useMatrices();
    const {data: vectors, isLoading: areVectorsLoading} = useVectors();
    const createOperationMutation = useCreateOperation();
    const [name, setName] = useState("");
    const [description, setDescription] = useState("");
    const [operandValues, setOperandValues] = useState<Record<number, string[]>>({});
    const [formError, setFormError] = useState<string | null>(null);

    const currentOperationDomain = useWorkspaceSidebarStore(
        (state) => state.currentOperationDomain,
    );

    const setCurrentOperationDomain = useWorkspaceSidebarStore(
        (state) => state.setCurrentOperationDomain,
    );
    const currentOperationCategory = useWorkspaceSidebarStore(
        (state) => state.currentOperationCategory,
    );
    const setCurrentOperationCategory = useWorkspaceSidebarStore(
        (state) => state.setCurrentOperationCategory,
    );
    const currentOperationDefinition = useWorkspaceSidebarStore(
        (state) => state.currentOperationDefinition,
    );
    const setCurrentOperationDefinition = useWorkspaceSidebarStore(
        (state) => state.setCurrentOperationDefinition,
    );

    const selectedDefinition = operationDefinitions?.find(
        (definition) => definition.operation_id === currentOperationDefinition,
    );

    function selectDomain(domain: OperationDomainType) {
        if (domain !== currentOperationDomain) {
            // Domain changes reset dependent selectors so an old operation cannot be submitted.
            setCurrentOperationDomain(domain);
            setCurrentOperationCategory(operationCategories[domain][0]);
            setCurrentOperationDefinition(null);
        }
    }

    function selectOperation(operationId: string) {
        const definition = operationDefinitions?.find(
            (operation) => operation.operation_id === operationId,
        );

        // Operand inputs and custom metadata belong to the selected definition, so reset them together.
        setCurrentOperationDefinition(operationId);
        setOperandValues(definition
            ? createInitialOperandValues(definition.operands)
            : {});
        setName("");
        setDescription("");
        setFormError(null);
    }

    function updateOperandValue(
        groupIndex: number,
        inputIndex: number,
        value: string,
        operand: OperationDefinitionOperand,
    ) {
        setOperandValues((current) => {
            const values = [
                ...(current[groupIndex]
                    ?? createInitialOperandValues([operand])[0]),
            ];
            values[inputIndex] = value;

            if (value.trim().length === 0) {
                // Removing a value also hides any optional inputs that followed it.
                values.length = inputIndex + 1;
            }

            return {
                ...current,
                [groupIndex]: values,
            };
        });
        setFormError(null);
    }

    function handleSubmit(event: FormEvent<HTMLFormElement>) {
        event.preventDefault();

        if (!selectedDefinition) {
            setFormError("Choose an operation before continuing.");
            return;
        }

        if (!name.trim() || !description.trim()) {
            setFormError("Enter both an operation name and a description.");
            return;
        }

        const result = buildOperationRequest({
            name: name.trim(),
            description: description.trim(),
            domain: currentOperationDomain,
            category: currentOperationCategory,
            definition: selectedDefinition,
            operandValues,
            activeDatasetId,
        });

        if (!result.request) {
            setFormError(result.error);
            return;
        }

        setFormError(null);
        createOperationMutation.mutate(result.request, {
            onSuccess: onClose,
            onError: (mutationError) => setFormError(
                getRequestErrorMessage(mutationError, "adding this operation"),
            ),
        });
    }

    return <Modal
        header="Add operation"
        subHeader="Choose an operation, give it a name, and provide its required inputs."
        contentClassName="add-operation-modal-content"
        onClose={onClose}
    >
        <Form className="add-operation-form" onSubmit={handleSubmit}>
            {/* Group the domain, metadata, operand, and submission sections for a readable form flow. */}
            <OperationDomainSelect
                value={currentOperationDomain}
                onSelect={selectDomain}
            />


            <OperationMetadataFields
                name={name}
                description={description}
                domain={currentOperationDomain}
                category={currentOperationCategory}
                operationDefinition={currentOperationDefinition}
                operationDefinitions={operationDefinitions ?? []}
                operationEmptyMessage={isLoading
                    ? "Loading operations..."
                    : error
                        ? "Could not load operations. Please try again."
                        : "No operations are available in this category."
                }
                onNameChange={setName}
                onDescriptionChange={setDescription}
                onCategorySelect={(category) => {
                    setCurrentOperationCategory(category);
                    setCurrentOperationDefinition(null);
                    setOperandValues({});
                }}
                onOperationSelect={selectOperation}
            />


            {/* Ma'am, this part is admittedly AI and I BARELY understand a single thing here. */}
            {selectedDefinition && (
                <OperationOperandFields
                    operands={selectedDefinition.operands}
                    operandValues={operandValues}
                    activeDataset={activeDataset}
                    matrices={matrices ?? []}
                    vectors={vectors ?? []}
                    areMatricesLoading={areMatricesLoading}
                    areVectorsLoading={areVectorsLoading}
                    onValueChange={updateOperandValue}
                />
            )}


            {formError && (
                <Banner
                    bannerType="error"
                    bannerSize="small"
                    icon={faCircleExclamation}
                    text={formError}
                />
            )}


            <FormSubmit disabled={createOperationMutation.isPending}>
                <span className="button-icon">
                    <FontAwesomeIcon icon={faCirclePlus} />
                </span>

                <span className="button-text">
                    {
                        createOperationMutation.isPending
                            ? "Adding operation..."
                            : "Add operation"
                    }
                </span>
            </FormSubmit>
        </Form>
    </Modal>
}