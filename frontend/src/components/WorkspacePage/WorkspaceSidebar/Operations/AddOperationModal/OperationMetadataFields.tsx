import OperationInputSelect from "./OperationInputSelect.tsx";
import type {IInputSelectOption} from "./OperationInputSelect.tsx";
import type {
    OperationCategoryType,
    OperationDomainType,
} from "../../../../../stores/workspaceSidebarStore.ts";
import {operationCategories} from "./operationCategories.ts";
import {toTitleCase} from "../../../../../utils.ts";
import {FormField} from "../../../../utils/Form/FormField.tsx";
import {TextBox} from "../../../../utils/Input/Input.tsx";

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
    operationDefinition: string | null;
    operationDefinitions: IOperationDefinitionOption[];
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
    operationDefinition,
    operationDefinitions,
    operationEmptyMessage,
    onNameChange,
    onDescriptionChange,
    onCategorySelect,
    onOperationSelect,
}: IOperationMetadataFields) {
    const categoryOptions: IInputSelectOption<OperationCategoryType>[]
        = operationCategories[domain].map((currentCategory) => ({
            value: currentCategory,
            label: toTitleCase(currentCategory),
        }));

    // The operation list follows the selected category; stale selections are cleared by the caller.
    const operationOptions: IInputSelectOption<string>[] = operationDefinitions
        .filter((definition) => definition.category === category)
        .map((definition) => ({
            value: definition.operation_id,
            label: definition.name,
            description: definition.description,
        }));

    return <div className="input-group">
        <div className="input-group input-group-row">
            <FormField htmlFor="operation-name" label="Operation name:">
                <TextBox
                    id="operation-name"
                    placeholder="e.g. Study results"
                    type="text"
                    required
                    value={name}
                    onChange={(event) => onNameChange(event.target.value)}
                />
            </FormField>

            <FormField htmlFor="operation-description" label="Description:">
                <TextBox
                    id="operation-description"
                    placeholder="Briefly describe this operation"
                    type="text"
                    required
                    value={description}
                    onChange={(event) => onDescriptionChange(event.target.value)}
                />
            </FormField>
        </div>

        <div className="input-group input-group-row">
            <FormField label="Category:">
                <OperationInputSelect
                    options={categoryOptions}
                    value={category}
                    placeholder="Choose a category"
                    emptyMessage="No categories available"
                    onSelect={onCategorySelect}
                />
            </FormField>

            <FormField label="Operation:">
                <OperationInputSelect
                    options={operationOptions}
                    value={operationDefinition}
                    placeholder="Choose an operation"
                    emptyMessage={operationEmptyMessage}
                    onSelect={onOperationSelect}
                />
            </FormField>
        </div>
    </div>;
}