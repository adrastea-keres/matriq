import "./AddOperationModal.css";

import {useState} from "react";
import {FontAwesomeIcon} from "@fortawesome/react-fontawesome";
import {faCircleExclamation, faCirclePlus} from "@fortawesome/free-solid-svg-icons";

import {useAddOperation, useOperationDefinitions} from "../../../../../hooks/use-operations.ts";
import {useDatasets} from "../../../../../hooks/use-datasets.ts";
import {useMatrices} from "../../../../../hooks/use-matrices.ts";
import {useVectors} from "../../../../../hooks/use-vectors.ts";

import type {OperationDefinitionOperand} from "../../../../../schemas/operationSchemas.ts";

import {
    type OperationCategoryType,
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
import {operationCategories} from "./operationCategories.ts";
import {
    buildAddOperationRequest,
    createInitialOperandValues,
} from "./operationFormUtils.ts";
import {getRequestErrorMessage} from "../../../../../utils.ts";
import OperationOperandGroup from "./OperationOperandGroup.tsx";

interface IAddOperationModal {
    onClose: () => void;
}

export default function AddOperationModal({onClose}: IAddOperationModal) {
    // Form state
    const [name, setName] = useState("");
    const [description, setDescription] = useState("");

    // So each OperationDefinition is an operand group,
    // and it may have potentially multiple operands.
    // Simply put, we're gonna represent them through a record,
    // where the key represents the operand group's index,
    // while the value represents the operand values for that group.
    const [operandValues, setOperandValues] = useState<Record<number, string[]>>({});

    const [formError, setFormError] = useState<string | null>(null);

    // Used to display the list of operation definitions and handle their logic.
    const {
        data: operationDefinitions,
        isLoading,
        error,
    } = useOperationDefinitions();

    // Used to display options for operand fields.
    const {
        activeDataset,
        activeDatasetId,
    } = useDatasets();

    const {
        data: matrices,
        isLoading: areMatricesLoading,
    } = useMatrices();

    const {
        data: vectors,
        isLoading: areVectorsLoading,
    } = useVectors();

    // Operation result creation logic
    const addOperationMutation = useAddOperation();

    // State management logic for the domain selection.
    const currentOperationDomain = useWorkspaceSidebarStore(
        (state) => state.currentOperationDomain,
    );
    const setCurrentOperationDomain = useWorkspaceSidebarStore(
        (state) => state.setCurrentOperationDomain,
    );

    // State management logic for the category selection.
    const currentOperationCategory = useWorkspaceSidebarStore(
        (state) => state.currentOperationCategory,
    );
    const setCurrentOperationCategory = useWorkspaceSidebarStore(
        (state) => state.setCurrentOperationCategory,
    );

    // State management logic for the operation selection
    // (and getting the corresponding definition).
    const currentOperationDefinition = useWorkspaceSidebarStore(
        (state) => state.currentOperationDefinition,
    );
    const setCurrentOperationDefinition = useWorkspaceSidebarStore(
        (state) => state.setCurrentOperationDefinition,
    );
    const selectedDefinition = operationDefinitions?.find(
        (definition) => definition.operation_id === currentOperationDefinition,
    );


    // When the user changes domain, we just set the current
    // domain to that then select its first category
    // and reset the currently selected definition.
    function selectDomain(selectedDomain: OperationDomainType) {
        if (selectedDomain !== currentOperationDomain) {
            setCurrentOperationDomain(selectedDomain);
            setCurrentOperationCategory(operationCategories[selectedDomain][0]);
            setCurrentOperationDefinition(null);
            setOperandValues({});
            setFormError(null);
        }
    }



    function selectCategory(selectedCategory: OperationCategoryType) {
        setCurrentOperationCategory(selectedCategory);
        setCurrentOperationDefinition(null);
        setOperandValues({});
        setFormError(null);
    }



    // Since OperationMetadataFields.tsx is using operation_id
    // for the option values, then we're gonna receive that instead
    // of the definition itself, so we have to derive that too.
    function selectOperation(selectedOperationId: string) {
        const selectedOperationDefinition = operationDefinitions?.find(
            (operation) =>
                operation.operation_id === selectedOperationId,
        );

        setCurrentOperationDefinition(selectedOperationId);
        setOperandValues(
            selectedOperationDefinition
                ? createInitialOperandValues(selectedOperationDefinition.operands)
                : {}
        );
        setFormError(null);
    }



    function updateOperandValue(
        groupIndex: number,
        inputIndex: number,
        newValue: string,
        operand: OperationDefinitionOperand,
    ) {
        setOperandValues((current) => {
            // This uses the existing values for the specified operand group,
            // but if it doesn't exist, then we prefill it with defaults.
            // Spread operator gives us a full copy of the array.
            const values = [
                ...(current[groupIndex]
                    ?? createInitialOperandValues([operand])[0]),
            ];

            values[inputIndex] = newValue;

            // In scalar inputs, if the user enters whitespace or clears input,
            // then we remove the following values/fields
            if (newValue.trim().length === 0) {
                // Removing a value also hides any optional inputs that followed it.
                // But the UI will still display fields according to visibleCount.
                values.length = inputIndex + 1;
            }

            // Only modify the affected operand group.
            return {
                ...current,
                [groupIndex]: values,
            };
        });

        setFormError(null);
    }




    function handleSubmit(e: React.SubmitEvent<HTMLFormElement>) {
        e.preventDefault();

        if (!selectedDefinition) {
            setFormError("Choose an operation before continuing.");
            return;
        }

        // Unreachable due to the browser requiring they're not empty.
        if (!name.trim() || !description.trim()) {
            setFormError("Enter both an operation name and a description.");
            return;
        }

        // Builds the CreateOperationRequest by
        const result = buildAddOperationRequest({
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

        addOperationMutation.mutate(
            result.request,
            {
                onSuccess: onClose,
                onError: (mutationError) => setFormError(
                    getRequestErrorMessage(mutationError, "adding this operation"),
                ),
            }
        );
    }





    return <Modal
        header="Add operation"
        subHeader="Choose an operation, give it a name, and provide its required inputs."
        contentClassName="add-operation-modal-content"
        onClose={onClose}
    >
        <Form className="add-operation-form" onSubmit={handleSubmit}>
            {/*A button group which isn't technically a field so it's not part of OperationMetadataFields.*/}
            <OperationDomainSelect
                value={currentOperationDomain}
                onSelect={selectDomain}
            />

            <OperationMetadataFields
                name={name}
                description={description}
                domain={currentOperationDomain}
                category={currentOperationCategory}

                currentOperationDefinition={currentOperationDefinition}
                operationDefinitionList={operationDefinitions ?? []}
                operationEmptyMessage={
                    // Used if there's ever a random error.
                    isLoading
                        ? "Loading operations..."
                    : error
                        ? "Could not load operations. Please try again."
                        : "No operations are available in this category."
                }

                onNameChange={setName}
                onDescriptionChange={setDescription}
                onCategorySelect={selectCategory}
                onOperationSelect={selectOperation}
            />


            {selectedDefinition && (
                <div className="operation-operand-list">
                    {selectedDefinition.operands.map((
                        operand,
                        groupIndex
                    ) => (

                        // Operands of the same exact configuration are
                        // grouped together, hence the group index.
                        <OperationOperandGroup
                            key={`${operand.label}-${groupIndex}`}
                            operand={operand}
                            groupIndex={groupIndex}
                            values={operandValues[groupIndex] ?? []}

                            activeDataset={activeDataset}
                            matrices={matrices ?? []}
                            vectors={vectors ?? []}

                            areMatricesLoading={areMatricesLoading}
                            areVectorsLoading={areVectorsLoading}
                            onValueChange={updateOperandValue}
                        />

                    ))}
                </div>
            )}

            {formError && (
                <Banner
                    variant="error"
                    size="small"
                    icon={faCircleExclamation}
                    text={formError}
                />
            )}

            <FormSubmit disabled={addOperationMutation.isPending}>
                <span className="button-icon">
                    <FontAwesomeIcon icon={faCirclePlus} />
                </span>

                <span className="button-text">
                    {
                        addOperationMutation.isPending
                            ? "Adding operation..."
                            : "Add operation"
                    }
                </span>
            </FormSubmit>
        </Form>
    </Modal>
}