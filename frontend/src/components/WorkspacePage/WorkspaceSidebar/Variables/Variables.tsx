import "./Variable.css";

import {useEffect} from "react";
import {faChevronRight, faFilter} from "@fortawesome/free-solid-svg-icons";
import {FontAwesomeIcon} from "@fortawesome/react-fontawesome";
import {useDatasets, useUpdateDatasetVariable} from "../../../../hooks/use-datasets.ts";
import {uiDropdownGroups, uiModalIds, useUIStore} from "../../../../stores/uiStore.ts";
import {Button} from "../../../utils/Button/Button.tsx";
import SidebarListState from "../../../utils/SidebarListState/SidebarListState.tsx";
import WorkspaceSidebarSection from "../components/WorkspaceSidebarSection/WorkspaceSidebarSection.tsx";
import FilterModal from "./FilterModal/FilterModal.tsx";



type VariableType = 'identifier' | 'numerical' | 'categorical';
const variableTypes: VariableType[] = ["identifier", "numerical", "categorical"];

export default function Variables() {
    // State management logic for variable type dropdown.
    const openDropdownId = useUIStore(
        (state) => state.openDropdowns[uiDropdownGroups.variableTypes] ?? null,
    );

    const toggleDropdown = useUIStore(
        (state) => state.toggleDropdown
    );

    const setDropdownOpen = useUIStore(
        (state) => state.setDropdownOpen
    );

    useEffect(() => () => {
        setDropdownOpen(uiDropdownGroups.variableTypes, null);
    }, [setDropdownOpen]);


    // State management logic for the "Create Filter" modal.
    const isFilterModalOpen = useUIStore(
        (state) => state.openModals[uiModalIds.addFilter] ?? false,
    );

    const setModalOpen = useUIStore((state) => state.setModalOpen);

    useEffect(() => () => {
        setModalOpen(uiModalIds.addFilter, false);
    }, [setModalOpen]);




    // Used to display the list of the active dataset's variables.
    const {
        activeDataset,
        isLoading,
        error,
    } = useDatasets();

    const variables = activeDataset?.metadata.variables ?? [];



    // Dataset variable type update logic
    const updateDatasetVariableMutation = useUpdateDatasetVariable();

    const handleVariableTypeUpdate = (
            activeDatasetId: string,
            variableId: string,
            variableType: VariableType,
    ) => {
        updateDatasetVariableMutation.mutate(
            {
                dataset_id: activeDatasetId,
                variable_id: variableId,
                type: variableType,
            },
        );
    }



    return <>
        <WorkspaceSidebarSection
            className="variables"
            title="Variables"
            count={variables.length}
            action={
                <Button
                    className="section-action"
                    title="Create filter"
                    disabled={!activeDataset || variables.length === 0}
                    onClick={() => setModalOpen(
                        uiModalIds.addFilter,
                        true
                    )}
                >
                    <FontAwesomeIcon icon={faFilter} />
                </Button>
            }
        >
            <SidebarListState
                isLoading={isLoading}
                error={error}
                isEmpty={!activeDataset || variables.length === 0}

                loadingTitle="Loading datasets..."
                loadingDescription="Currently snooping around the backend..."

                emptyTitle={
                    activeDataset
                        ? "No variables found"
                        : "No dataset selected"
                }

                emptyDescription={
                    activeDataset
                        ? "Please upload a dataset first."
                        : "Please upload or select a dataset first."
                }
            >
                {variables.map(variable => {
                        if (!activeDataset) return null;

                        const anchorId: string = `--variable-${variable.id}`;

                        return <div
                            key={variable.id}
                            style={{
                                anchorName: anchorId,
                            }}
                            className="variable"
                        >
                            <span className="variable-name">{variable.name}</span>

                            <button
                                className="input-select"
                                onClick={
                                    () => toggleDropdown(
                                        uiDropdownGroups.variableTypes,
                                        variable.id
                                    )
                                }
                            >
                                <span className="input-select-text">
                                    {variable.type}
                                </span>

                                <span className="input-select-arrow">
                                    <FontAwesomeIcon icon={faChevronRight} />
                                </span>
                            </button>

                            {openDropdownId === variable.id && (
                                <div
                                    style={{
                                        positionAnchor: anchorId,
                                    }}
                                    className="input-select-dropdown"
                                >
                                    {variableTypes.map((variableType: VariableType) => (
                                        <button
                                            key={variableType}
                                            className="input-select-dropdown-option"
                                            data-selected={variable.type === variableType}
                                            onClick={() => {
                                                handleVariableTypeUpdate(
                                                    activeDataset.dataset_id,
                                                    variable.id,
                                                    variableType
                                                );

                                                setDropdownOpen(
                                                    uiDropdownGroups.variableTypes,
                                                    null
                                                );
                                            }}
                                        >
                                            {
                                                variableType[0].toUpperCase()
                                                + variableType.slice(1)
                                            }
                                        </button>
                                    ))}

                                </div>
                            )}
                        </div>
                })}
            </SidebarListState>
        </WorkspaceSidebarSection>

        {isFilterModalOpen && activeDataset && (
            <FilterModal
                dataset={activeDataset}
                onClose={() => setModalOpen(uiModalIds.addFilter, false)}
            />
        )}
    </>;
}