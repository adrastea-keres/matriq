import "./InputSourceSection.css";

import {useEffect} from "react";

import {faMatrix} from "@fortawesome/free-brands-svg-icons";
import {FontAwesomeIcon} from "@fortawesome/react-fontawesome";
import {faTable, faCirclePlus, faCircleUp} from "@fortawesome/free-solid-svg-icons";

import {useWorkspaceSidebarStore} from "../../../../stores/workspaceSidebarStore.ts";
import {uiModalIds, useUIStore} from "../../../../stores/uiStore.ts";

import {Button} from "../../../utils/Button/Button.tsx";
import {ButtonGroup, ButtonGroupItem} from "../../../utils/ButtonGroup/ButtonGroup.tsx";
import WorkspaceSidebarSection from "../components/WorkspaceSidebarSection/WorkspaceSidebarSection.tsx";
import UploadDatasetModal from "./InputSourceModal/UploadDatasetModal.tsx";
import CreateMatrixVectorModal from "./InputSourceModal/CreateMatrixVectorModal.tsx";

export default function InputSourceSection() {
    // State management logic for the "Input Source" modal.
    const isModalOpen = useUIStore(
        (state) => state.openModals[uiModalIds.inputSource] ?? false,
    );
    const setModalOpen = useUIStore((state) => state.setModalOpen);

    useEffect(() => () => {
        setModalOpen(uiModalIds.inputSource, false);
    }, [setModalOpen]);

    const currentInputSource = useWorkspaceSidebarStore(
        (state) => state.currentInputSource,
    );

    const setCurrentInputSource = useWorkspaceSidebarStore(
        (state) => state.setCurrentInputSource,
    );



    return <>
        <WorkspaceSidebarSection className="input-source" title="Input Source">
            <ButtonGroup>
                <ButtonGroupItem
                    active={currentInputSource === 'dataset'}
                    onClick={() => setCurrentInputSource('dataset')}
                >
                    <FontAwesomeIcon className="button-group-item-icon" icon={faTable} />
                    Dataset
                </ButtonGroupItem>

                <ButtonGroupItem
                    active={currentInputSource === 'matrix-vector'}
                    onClick={() => setCurrentInputSource('matrix-vector')}
                >
                    <FontAwesomeIcon className="button-group-item-icon" icon={faMatrix} />
                    Matrix/Vector
                </ButtonGroupItem>
            </ButtonGroup>

            <div className="input-source-upload-group">
                <Button
                    className="input-source-upload"
                    variant="primary"
                    onClick={() => setModalOpen(
                        uiModalIds.inputSource,
                        true
                    )}
                >
                    <span className="button-icon">
                        <FontAwesomeIcon
                            className="icon"
                            icon={
                                currentInputSource === 'dataset'
                                    ? faCircleUp
                                    : faCirclePlus
                            }
                        />
                    </span>

                    <span className="button-text">
                        {
                            currentInputSource === 'dataset'
                                ? "Upload"
                                : "Create"
                        }
                    </span>
                </Button>
            </div>
        </WorkspaceSidebarSection>

        {isModalOpen && (
            currentInputSource === 'dataset'
                ? <UploadDatasetModal
                    onClose={() => setModalOpen(
                        uiModalIds.inputSource,
                        false
                    )}
                />

                : <CreateMatrixVectorModal
                    onClose={() => setModalOpen(
                        uiModalIds.inputSource,
                        false
                    )}
                />

        )}
    </>;
}