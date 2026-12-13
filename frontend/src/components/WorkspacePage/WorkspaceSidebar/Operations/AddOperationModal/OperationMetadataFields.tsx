import OperationInputSelect from "./OperationInputSelect.tsx";
import type {IInputSelectOption} from "./OperationInputSelect.tsx";
import type {
    OperationCategoryType,
    OperationDomainType,
} from "../../../../../stores/workspaceSidebarStore.ts";
import {operationCategories} from "./operationCategories.ts";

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

function toTitleCase(value: string): string {
    return value
        .replace(/([a-z0-9])([A-Z])/g, "$1 $2")
        .replace(/[_-]+/g, " ")
        .replace(/\b\w/g, (character) => character.toUpperCase());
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
            <div className="input-item">
                <label htmlFor="operation-name">Name:</label>
                <input
                    id="operation-name"
                    className="input-textbox"
                    placeholder="Name"
                    type="text"
                    required
                    value={name}
                    onChange={(event) => onNameChange(event.target.value)}
                />
            </div>

            <div className="input-item">
                <label htmlFor="operation-description">Description:</label>
                <input
                    id="operation-description"
                    className="input-textbox"
                    placeholder="Description"
                    type="text"
                    required
                    value={description}
                    onChange={(event) => onDescriptionChange(event.target.value)}
                />
            </div>
        </div>

        <div className="input-group input-group-row">
            <div className="input-item">
                <label>Category</label>
                <OperationInputSelect
                    options={categoryOptions}
                    value={category}
                    placeholder="Select category"
                    emptyMessage="No categories available"
                    onSelect={onCategorySelect}
                />
            </div>

            <div className="input-item">
                <label>Operation</label>
                <OperationInputSelect
                    options={operationOptions}
                    value={operationDefinition}
                    placeholder="Select operation"
                    emptyMessage={operationEmptyMessage}
                    onSelect={onOperationSelect}
                />
            </div>
        </div>
    </div>;
}