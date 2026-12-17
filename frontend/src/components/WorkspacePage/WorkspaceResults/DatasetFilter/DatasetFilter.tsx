import "./DatasetFilter.css";

import {useId} from "react";

import type {Dataset} from "../../../../schemas/datasetSchemas.ts";
import {
    type FilterValueOperator,
    type GetFilterResponse,
} from "../../../../schemas/filterSchemas.ts";
import {useDeleteFilter, useUpdateFilter} from "../../../../hooks/use-filters.ts";
import ResourceRow from "../../WorkspaceSidebar/components/ResourceRow/ResourceRow.tsx";
import {Badge} from "../../../utils/Badge/Badge.tsx";
import {CheckboxInput} from "../../../utils/Input/Input.tsx";

interface IWorkspaceFilter {
    filter: GetFilterResponse;
    dataset: Dataset | null;
}

const operatorLabels: Record<FilterValueOperator, string> = {
    equals: "equals",
    not_equals: "does not equal",
    greater_than: "is greater than",
    greater_than_equal_to: "is at least",
    less_than: "is less than",
    less_than_equal_to: "is at most",
};



function describeCondition(
    filter: GetFilterResponse,
    dataset: Dataset | null,
): string {
    const condition = filter.conditions[0];
    if (!condition) return "No conditions";

    const variableName = dataset?.metadata.variables.find(
        (variable) => variable.id === condition.target_variable,
    )?.name ?? condition.target_variable;

    if (condition.type === "range") {
        const rangeType = condition.inclusive ? "inclusive" : "exclusive";
        return `${variableName} is between ${condition.min} and ${condition.max} (${rangeType})`;
    }

    const values = condition.target_values.map(String).join(", ");
    return `${variableName} ${operatorLabels[condition.operator]} ${values}`;
}



export default function DatasetFilter({filter, dataset}: IWorkspaceFilter) {
    const activeCheckboxId = useId();
    const updateFilterMutation = useUpdateFilter();
    const deleteFilterMutation = useDeleteFilter();

    function handleActiveChange(active: boolean) {
        updateFilterMutation.mutate({
            dataset_id: filter.dataset_id,
            filter_id: filter.filter_id,
            name: filter.name,
            active,
        });
    }

    return <ResourceRow
        className="workspace-filter-entry"
        bodyClassName="workspace-filter-body"
        onDelete={() => deleteFilterMutation.mutate({
            dataset_id: filter.dataset_id,
            filter_id: filter.filter_id,
        })}
        trailing={
            <label
                className="workspace-filter-active"
                htmlFor={activeCheckboxId}
            >
                <span>Active</span>
                <CheckboxInput
                    id={activeCheckboxId}
                    checked={filter.metadata.active}
                    disabled={updateFilterMutation.isPending}
                    onChange={
                        (e) =>
                            handleActiveChange(e.target.checked)
                    }
                />
            </label>
        }
    >
        <div className="workspace-filter-top-details">
            <h1 className="workspace-filter-name">{filter.name}</h1>

            <Badge className="workspace-filter-condition" variant="primary-s1">
                {describeCondition(filter, dataset)}
            </Badge>
        </div>

        <div className="workspace-filter-bottom-details">
            <span>
                {filter.excludes
                    ? "Exclude matching observations"
                    : "Include matching observations (exclude all others)"}
            </span>

            <span>•</span>

            <span>
                {filter.metadata.observations_in} observations included
            </span>

            <span>•</span>

            <span>
                {filter.metadata.observations_out} observations excluded
            </span>
        </div>
    </ResourceRow>;
}