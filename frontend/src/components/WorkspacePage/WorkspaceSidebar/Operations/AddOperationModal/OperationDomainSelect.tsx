import {FontAwesomeIcon} from "@fortawesome/react-fontawesome";
import {
    faChartLine,
    faLayerGroup,
    faSquareRootVariable,
} from "@fortawesome/free-solid-svg-icons";

import {ButtonGroup, ButtonGroupItem} from "../../../../utils/ButtonGroup/ButtonGroup.tsx";
import {FormField} from "../../../../utils/Form/FormField.tsx";
import type {OperationDomainType} from "../../../../../stores/workspaceSidebarStore.ts";

interface IOperationDomainSelect {
    value: OperationDomainType;
    onSelect: (domain: OperationDomainType) => void;
}

export default function OperationDomainSelect({
    value,
    onSelect,
}: IOperationDomainSelect) {
    return <FormField label="Domain">
        <ButtonGroup>
            <ButtonGroupItem
                active={value === "statistics"}
                onClick={() => onSelect("statistics")}
            >
                <FontAwesomeIcon className="button-group-item-icon" icon={faChartLine} />
                Statistics
            </ButtonGroupItem>

            <ButtonGroupItem
                active={value === "linear_algebra"}
                onClick={() => onSelect("linear_algebra")}
            >
                <FontAwesomeIcon className="button-group-item-icon" icon={faSquareRootVariable} />
                Linear Algebra
            </ButtonGroupItem>

            <ButtonGroupItem
                active={value === "aggregation"}
                onClick={() => onSelect("aggregation")}
            >
                <FontAwesomeIcon className="button-group-item-icon" icon={faLayerGroup} />
                Aggregation
            </ButtonGroupItem>
        </ButtonGroup>
    </FormField>;
}