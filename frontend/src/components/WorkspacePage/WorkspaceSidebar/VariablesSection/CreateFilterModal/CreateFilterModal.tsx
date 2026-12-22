import "./CreateFilterModal.css";

import {useState} from "react";

import {FontAwesomeIcon} from "@fortawesome/react-fontawesome";
import {
    faCircleCheck,
    faCircleExclamation,
    faFilter,
} from "@fortawesome/free-solid-svg-icons";

import type {Dataset} from "../../../../../schemas/datasetSchemas.ts";
import {
    type FilterValueOperator,
    type CreateFilterMutationRequest,
} from "../../../../../schemas/filterSchemas.ts";
import {useCreateFilter} from "../../../../../hooks/use-filters.ts";
import Banner from "../../../../utils/Banner/Banner.tsx";
import {ButtonGroup, ButtonGroupItem} from "../../../../utils/ButtonGroup/ButtonGroup.tsx";
import {Form, FormSubmit} from "../../../../utils/Form/Form.tsx";
import {FormField} from "../../../../utils/Form/FormField.tsx";
import Modal from "../../../../utils/Modal/Modal.tsx";
import OperationDropdown from "../../OperationsSection/AddOperationModal/OperationDropdown.tsx";
import {TextAreaInput, TextBoxInput} from "../../../../utils/Input/Input.tsx";
import {getRequestErrorMessage} from "../../../../../utils.ts";

interface IFilterModal {
    dataset: Dataset;
    onClose: () => void;
}

type FilterMode = "value" | "range";

const valueOperators: {value: FilterValueOperator; label: string}[] = [
    {value: "equals", label: "Equals"},
    {value: "not_equals", label: "Does not equal"},
    {value: "greater_than", label: "Greater than"},
    {value: "greater_than_equal_to", label: "Greater than or equal to"},
    {value: "less_than", label: "Less than"},
    {value: "less_than_equal_to", label: "Less than or equal to"},
];

const numericValueOperators: FilterValueOperator[] = [
    "greater_than",
    "greater_than_equal_to",
    "less_than",
    "less_than_equal_to",
];

export default function CreateFilterModal({dataset, onClose}: IFilterModal) {
    // Form state
    const [name, setName] = useState("");
    const [variableId, setVariableId] = useState("");
    const [mode, setMode] = useState<FilterMode>("value");
    const [operator, setOperator] = useState<FilterValueOperator>("equals");
    const [values, setValues] = useState("");
    const [minimum, setMinimum] = useState("");
    const [maximum, setMaximum] = useState("");
    const [excludes, setExcludes] = useState(true);
    const [formError, setFormError] = useState<string | null>(null);



    // Filter creation logic
    const createFilterMutation = useCreateFilter();
    const selectedVariable = dataset.metadata.variables.find(
        (variable) => variable.id === variableId,
    );

    function handleSubmit(e: React.SubmitEvent<HTMLFormElement>) {
        e.preventDefault();
        setFormError(null);

        if (!name.trim()) {
            setFormError("Enter a name for the filter.");
            return;
        }

        if (!selectedVariable) {
            setFormError("Choose a variable to filter.");
            return;
        }

        let condition: CreateFilterMutationRequest["conditions"][number];

        if (mode === "range") {
            if (selectedVariable.type !== "numerical") {
                setFormError(
                    "Range mode requires a numerical variable. Choose one or switch to Value mode.",
                );
                return;
            }

            if (!minimum.trim() || !maximum.trim()) {
                setFormError("Enter both a minimum and a maximum value.");
                return;
            }

            const min = Number(minimum);
            const max = Number(maximum);

            if (!Number.isFinite(min) || !Number.isFinite(max)) {
                setFormError("Enter valid numbers for both range boundaries.");
                return;
            }

            if (min >= max) {
                setFormError("Minimum must be less than maximum.");
                return;
            }

            condition = {
                type: "range",
                target_variable: selectedVariable.id,
                min,
                max,
                inclusive: true,
            };
        } else {
            const targetValues = values.split(",").map((value) => value.trim());

            if (!values.trim() || targetValues.some((value) => value.length === 0)) {
                setFormError("Enter one or more comma-separated values, with no empty entries.");
                return;
            }

            if (
                numericValueOperators.includes(operator)
                && selectedVariable.type !== "numerical"
            ) {
                setFormError("Choose a numerical variable for greater-than or less-than comparisons.");
                return;
            }

            if (numericValueOperators.includes(operator) && targetValues.length !== 1) {
                setFormError("This operator accepts exactly one value. Remove any additional values.");
                return;
            }

            const parsedValues = selectedVariable.type === "numerical"
                ? targetValues.map(Number)
                : targetValues;

            if (
                Array.isArray(parsedValues)
                && parsedValues.some((value) =>
                    typeof value === "number" && !Number.isFinite(value)
                )
            ) {
                setFormError("Enter valid numbers for the selected numerical variable.");
                return;
            }

            condition = {
                type: "value",
                target_variable: selectedVariable.id,
                operator,
                target_values: parsedValues,
            };
        }

        createFilterMutation.mutate(
            {
                dataset_id: dataset.dataset_id,
                name: name.trim(),
                excludes,
                conditions: [condition],
            },
            {
                onSuccess: () => {
                    setName("");
                    setVariableId("");
                    setMode("value");
                    setOperator("equals");
                    setValues("");
                    setMinimum("");
                    setMaximum("");
                    setExcludes(true);
                },
            },
        );
    }

    return <Modal
        header="Create filter"
        subHeader={`Create a filter for ${dataset.title}.`}
        onClose={onClose}
        contentClassName="filter-modal-content"
    >
        <Form onSubmit={handleSubmit}>
            <div className="input-group">
                <FormField htmlFor="filter-name" label="Filter name:">
                    <TextBoxInput
                        type="text"
                        id="filter-name"
                        placeholder="e.g. High-scoring observations"
                        required
                        value={name}
                        onChange={(e) => setName(e.target.value)}
                    />
                </FormField>

                <FormField htmlFor="filter-variable" label="Variable:">

                    <div className="filter-custom-select">
                        <OperationDropdown
                            id="filter-variable"
                            options={
                                dataset.metadata.variables.map((variable) => ({
                                    value: variable.id,
                                    label: `${variable.name} (${variable.type})`,
                                }))
                            }
                            value={variableId || null}
                            placeholder="Choose a variable"
                            emptyMessage="No variables available"
                            onSelect={setVariableId}
                        />
                    </div>

                </FormField>
            </div>

            <FormField label="Mode:">
                <ButtonGroup>
                    <ButtonGroupItem
                        active={mode === "value"}
                        onClick={() => setMode("value")}
                    >
                        Value
                    </ButtonGroupItem>
                    <ButtonGroupItem
                        active={mode === "range"}
                        onClick={() => setMode("range")}
                    >
                        Range
                    </ButtonGroupItem>
                </ButtonGroup>
            </FormField>

            <FormField label="Observation rule:">
                <ButtonGroup>
                    <ButtonGroupItem
                        active={excludes}
                        onClick={() => setExcludes(true)}
                    >
                        Exclude
                    </ButtonGroupItem>
                    <ButtonGroupItem
                        active={!excludes}
                        onClick={() => setExcludes(false)}
                    >
                        Include (exclude else)
                    </ButtonGroupItem>
                </ButtonGroup>
            </FormField>

            {mode === "value" ? (

                <div className="input-group">
                    <FormField htmlFor="filter-operator" label="Operator:">
                        <div className="filter-custom-select">
                            <OperationDropdown
                                id="filter-operator"
                                options={valueOperators}
                                value={operator}
                                placeholder="Choose an operator"
                                emptyMessage="No operators available"
                                onSelect={setOperator}
                            />
                        </div>
                    </FormField>

                    <FormField htmlFor="filter-values" label="Match values (comma-separated):">
                        <TextAreaInput
                            id="filter-values"
                            placeholder="e.g. 1, 2, 3 or category names"
                            value={values}
                            onChange={(e) => setValues(e.target.value)}
                        />
                    </FormField>
                </div>

            ) : (

                <div className="input-group input-group-row">
                    <FormField htmlFor="filter-minimum" label="Minimum value:">
                        <TextBoxInput
                            type="number"
                            step="any"
                            id="filter-minimum"
                            placeholder="e.g. 0"
                            value={minimum}
                            onChange={(e) => setMinimum(e.target.value)}
                        />
                    </FormField>

                    <FormField htmlFor="filter-maximum" label="Maximum value:">
                        <TextBoxInput
                            type="number"
                            step="any"
                            id="filter-maximum"
                            placeholder="e.g. 100"
                            value={maximum}
                            onChange={(e) => setMaximum(e.target.value)}
                        />
                    </FormField>
                </div>

            )}

            <FormSubmit disabled={createFilterMutation.isPending}>
                <span className="button-icon">
                    <FontAwesomeIcon icon={faFilter} />
                </span>

                <span className="button-text">
                    {createFilterMutation.isPending ? "Creating filter..." : "Create filter"}
                </span>
            </FormSubmit>
        </Form>

        {formError && (
            <Banner
                variant="error"
                size="small"
                icon={faCircleExclamation}
                text={formError}
            />
        )}

        {createFilterMutation.isSuccess && (
            <Banner
                variant="success"
                size="small"
                icon={faCircleCheck}
                text="Filter created successfully."
            />
        )}

        {createFilterMutation.isError && (
            <Banner
                variant="error"
                size="small"
                icon={faCircleExclamation}
                text={getRequestErrorMessage(
                    createFilterMutation.error,
                    "creating this filter",
                )}
            />
        )}
    </Modal>;
}