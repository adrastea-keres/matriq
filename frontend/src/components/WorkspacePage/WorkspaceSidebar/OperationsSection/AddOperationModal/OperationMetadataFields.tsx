import OperationDropdown from "./OperationDropdown.tsx";
import type {IInputSelectOption} from "./OperationDropdown.tsx";
import type {
    OperationCategoryType,
    OperationDomainType,
} from "../../../../../stores/workspaceSidebarStore.ts";
import {operationCategories} from "./operationCategories.ts";
import {toTitleCase} from "../../../../../utils.ts";
import {FormField} from "../../../../utils/Form/FormField.tsx";
import {TextBoxInput} from "../../../../utils/Input/Input.tsx";

interface IOperationDefinitionOption {
    operation_id: string;
    name: string;
    description: string;
    category: string;
}

interface IOperationMetadataFields {
    name: string;
    description: string;
    domain: OperationDomainType;
    category: OperationCategoryType;

    currentOperationDefinition: string | null;
    operationDefinitionList: IOperationDefinitionOption[];
    operationEmptyMessage: string;

    onNameChange: (name: string) => void;
    onDescriptionChange: (description: string) => void;
    onCategorySelect: (category: OperationCategoryType) => void;
    onOperationSelect: (operationId: string) => void;
}

export default function OperationMetadataFields({
    name,
    description,
    domain,
    category,

    currentOperationDefinition,
    operationDefinitionList,
    operationEmptyMessage,

    onNameChange,
    onDescriptionChange,
    onCategorySelect,
    onOperationSelect,
}: IOperationMetadataFields) {
    // Basically just a transformation into an object containing value and label.
    // Didn't really know you could use map this way, but here we are.
    const categoryOptions: IInputSelectOption<OperationCategoryType>[]
        = operationCategories[domain].map((currentCategory) => ({
            value: currentCategory,
            label: toTitleCase(currentCategory),
        }));



    // Basically just select definitions matching the selected category.
    const operationOptions: IInputSelectOption<string>[] = operationDefinitionList
        .filter((definition) => definition.category === category)
        .map((definition) => ({
            value: definition.operation_id,
            label: definition.name,
            description: definition.description,
        }));



    return <div className="input-group">
        <div className="input-group input-group-row">
            <FormField htmlFor="operation-name" label="Operation name:">
                <TextBoxInput
                    id="operation-name"
                    placeholder="e.g. Study results"
                    type="text"
                    required
                    value={name}
                    onChange={
                        (e) =>
                            onNameChange(e.target.value)
                    }
                />
            </FormField>

            <FormField htmlFor="operation-description" label="Description:">
                <TextBoxInput
                    id="operation-description"
                    placeholder="Briefly describe this operation"
                    type="text"
                    required
                    value={description}
                    onChange={
                        (e) =>
                            onDescriptionChange(e.target.value)
                    }
                />
            </FormField>
        </div>

        <div className="input-group input-group-row">
            <FormField label="Category:">
                <OperationDropdown<OperationCategoryType>
                    dropdownOptions={categoryOptions}
                    value={category}
                    placeholder="Choose a category"
                    emptyMessage="No categories available"
                    onSelect={onCategorySelect}
                />
            </FormField>

            <FormField label="Operation:">
                <OperationDropdown
                    dropdownOptions={operationOptions}
                    value={currentOperationDefinition}
                    placeholder="Choose an operation"
                    emptyMessage={operationEmptyMessage}
                    onSelect={onOperationSelect}
                />
            </FormField>
        </div>
    </div>;
}