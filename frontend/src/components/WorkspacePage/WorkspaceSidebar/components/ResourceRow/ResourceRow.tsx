import "./ResourceRow.css";

import type {CSSProperties, ReactNode} from "react";
import {faXmark} from "@fortawesome/free-solid-svg-icons";
import {FontAwesomeIcon} from "@fortawesome/react-fontawesome";

import {Button} from "../../../../utils/Button/Button.tsx";

interface IResourceRow {
    className: string;
    bodyClassName: string;
    onDelete: () => void;
    style?: CSSProperties;
    trailing?: ReactNode;
    children: ReactNode;
}

export default function ResourceRow({
    className,
    bodyClassName,
    onDelete,
    style,
    trailing,
    children,
}: IResourceRow) {
    return <div className={`workspace-resource-row ${className}`} style={style}>
        <Button
            type="button"
            className="workspace-resource-row-delete"
            onClick={onDelete}
        >
            <FontAwesomeIcon icon={faXmark} />
        </Button>

        <div className={`workspace-resource-row-body ${bodyClassName}`}>
            {children}
        </div>

        {trailing}
    </div>;
}