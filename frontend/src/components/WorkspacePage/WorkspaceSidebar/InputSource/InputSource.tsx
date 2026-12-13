import "./InputSource.css";

import {useState} from "react";

import {faMatrix} from "@fortawesome/free-brands-svg-icons";
import {FontAwesomeIcon} from "@fortawesome/react-fontawesome";
import {faTable, faCirclePlus, faCircleUp} from "@fortawesome/free-solid-svg-icons";

import {useWorkspaceSidebarStore} from "../../../../stores/workspaceSidebarStore.ts";

import {Button} from "../../../utils/Button/Button.tsx";
import DatasetInputSourceModal from "./InputSourceModal/DatasetInputSourceModal.tsx";
import MatrixVectorInputSourceModal from "./InputSourceModal/MatrixVectorInputSourceModal.tsx";

export default function InputSource() {
    const [isModalOpen, setIsModalOpen] = useState(false);

    const currentInputSource = useWorkspaceSidebarStore(
        (state) => state.currentInputSource,
    );

    const setCurrentInputSource = useWorkspaceSidebarStore(
        (state) => state.setCurrentInputSource,
    );

    return <>
        <section className="workspace-sidebar-section input-source">
            <header className="section-header">
                <h1>Input Source</h1>
            </header>

            <div className="button-group">
                <button
                    className={
                        `button-group-item button-base
                        ${currentInputSource === 'dataset' ? 'active' : ''}`
                    }
                    onClick={() => setCurrentInputSource('dataset')}
                >
                    <FontAwesomeIcon className="button-group-item-icon" icon={faTable} />
                    Dataset
                </button>

                <button
                    className={
                        `button-group-item button-base
                        ${currentInputSource === 'matrix-vector' ? 'active' : ''}`
                    }
                    onClick={() => setCurrentInputSource('matrix-vector')}
                >
                    <FontAwesomeIcon className="button-group-item-icon" icon={faMatrix} />
                    Matrix/Vector
                </button>
            </div>

            <div className="input-source-upload-group">
                <Button
                    className="input-source-upload"
                    buttonType="primary"
                    onClick={() => setIsModalOpen(true)}
                >
                    <span className="button-icon">
                        <FontAwesomeIcon
                            className="icon"
                            icon={currentInputSource === 'dataset' ? faCircleUp : faCirclePlus}
                        />
                    </span>

                    <span className="button-text">
                        {currentInputSource === 'dataset' ? "Upload" : "Create"}
                    </span>
                </Button>

                {currentInputSource === 'dataset' && (
                    <span className="input-source-upload-note">CSV · XLSX</span>
                )}
            </div>
        </section>

        {isModalOpen && (
            currentInputSource === 'dataset'
                ? <DatasetInputSourceModal onClose={() => setIsModalOpen(false)} />
                : <MatrixVectorInputSourceModal onClose={() => setIsModalOpen(false)} />
        )}
    </>;
}