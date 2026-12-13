import {FontAwesomeIcon} from "@fortawesome/react-fontawesome";
import {
    faChartLine,
    faLayerGroup,
    faSquareRootVariable,
} from "@fortawesome/free-solid-svg-icons";

import {Button} from "../../../../utils/Button/Button.tsx";
import type {OperationDomainType} from "../../../../../stores/workspaceSidebarStore.ts";

interface IOperationDomainSelect {
    value: OperationDomainType;
    onSelect: (domain: OperationDomainType) => void;
}

export default function OperationDomainSelect({
    value,
    onSelect,
}: IOperationDomainSelect) {
    return <div className="button-group">
        <Button
            type="button"
            className={`button-group-item ${value === "statistics" ? "active" : ""}`}
            onClick={() => onSelect("statistics")}
        >
            <FontAwesomeIcon className="button-group-item-icon" icon={faChartLine} />
            Statistics
        </Button>

        <Button
            type="button"
            className={`button-group-item ${value === "linear_algebra" ? "active" : ""}`}
            onClick={() => onSelect("linear_algebra")}
        >
            <FontAwesomeIcon className="button-group-item-icon" icon={faSquareRootVariable} />
            Linear Algebra
        </Button>

        <Button
            type="button"
            className={`button-group-item ${value === "aggregation" ? "active" : ""}`}
            onClick={() => onSelect("aggregation")}
        >
            <FontAwesomeIcon className="button-group-item-icon" icon={faLayerGroup} />
            Aggregation
        </Button>
    </div>;
}