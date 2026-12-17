import "./ResourceDataPreview.css";

import type {ReactNode} from "react";
import {Button} from "../../../../utils/Button/Button.tsx";

interface IResourceDataPreview {
    anchorName: string;
    isOpen: boolean;
    onToggle: () => void;
    children: ReactNode;
}

export default function ResourceDataPreview({
    anchorName,
    isOpen,
    onToggle,
    children,
}: IResourceDataPreview) {
    return <>
        <Button
            type="button"
            className="resource-data-preview-trigger"
            buttonType="primary"
            buttonSize="small"
            onClick={onToggle}
        >
            View
        </Button>

        {isOpen && (
            <div
                style={{positionAnchor: anchorName}}
                className="resource-data-preview-panel"
            >
                {children}
            </div>
        )}
    </>;
}