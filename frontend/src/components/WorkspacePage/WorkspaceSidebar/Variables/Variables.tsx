import "./Variable.css";

import {useState} from "react";
import {faChevronRight, faFilter} from "@fortawesome/free-solid-svg-icons";
import {FontAwesomeIcon} from "@fortawesome/react-fontawesome";
import {useDatasets, useUpdateDatasetVariable} from "../../../../hooks/use-datasets.ts";
import {Button} from "../../../utils/Button/Button.tsx";



type VariableType = 'identifier' | 'numerical' | 'categorical';
const variableTypes: VariableType[] = ["identifier", "numerical", "categorical"];

export default function Variables() {

    // Variable type selection dropdown logic
    const [openDropdownId, setOpenDropdownId] = useState<string | null>(null);
    const toggleDropdown = (dropdownId: string) => {
        setOpenDropdownId(prev => prev === dropdownId ? null : dropdownId);
    }

    const {
        activeDataset,
        isLoading,
        error,
    } = useDatasets();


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


    return <section className="workspace-sidebar-section variables">
        <header className="section-header">
            <div className="section-header-details">
                <h1>Variables</h1>
                <span className="section-header-count">
                    {activeDataset?.metadata.variables.length ?? "0"}
                </span>
            </div>

            <Button className="section-action">
                <FontAwesomeIcon icon={faFilter} />
            </Button>
        </header>

        <main className="section-body">
            {!activeDataset ? (
                <div className="no-content">
                    <h1>No dataset selected</h1>
                    <p>Please upload or select a dataset first.</p>
                </div>
            ) : isLoading ? (
                <div className="no-content">
                    <h1>Loading datasets...</h1>
                    <p>Currently snooping around the backend...</p>
                </div>
            ) : error ? (
                <div className="no-content">
                    <h1>Something went wrong :(</h1>
                    <p>{error.message}.</p>
                </div>
            ) : activeDataset.metadata.variables.length === 0 ? (
                <div className="no-content">
                    <h1>No variables found</h1>
                    <p>Please upload a dataset first.</p>
                </div>
            ) : (
                activeDataset.metadata.variables.map(variable => {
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
                            onClick={() => toggleDropdown(variable.id)}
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
                                        className="input-select-dropdown-option"
                                        data-selected={variable.type === variableType}
                                        onClick={() => {
                                            handleVariableTypeUpdate(
                                                activeDataset.dataset_id,
                                                variable.id,
                                                variableType
                                            );
                                            setOpenDropdownId(null);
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
                })
            )}
        </main>
    </section>
}