import "./WorkspaceResults.css";

import {useOperationResults} from "../../../hooks/use-operations.ts";
import {useFilters} from "../../../hooks/use-filters.ts";
import {useDatasets} from "../../../hooks/use-datasets.ts";

import OperationResult from "./OperationResult/OperationResult.tsx";
import DatasetFilter from "./DatasetFilter/DatasetFilter.tsx";
import {faPlus} from "@fortawesome/free-solid-svg-icons";
import {FontAwesomeIcon} from "@fortawesome/react-fontawesome";
import {uiModalIds, useUIStore} from "../../../stores/uiStore.ts";
import SidebarListState from "../../utils/SidebarListState/SidebarListState.tsx";


export default function WorkspaceResults() {
    // Used to open the "Add Operation" modal.
    const setModalOpen = useUIStore(
        (state) => state.setModalOpen
    );

    // Used to display the list of filters.
    const {activeDataset, activeDatasetId} = useDatasets();

    const {
        data: filters,
        isLoading: filtersIsLoading,
        error: filtersError,
    } = useFilters(activeDatasetId);

    // Used to display the list of operation results.
    const {
        data: operationResults,
    } = useOperationResults();

    return <>
        <main className="workspace-results">
            <section className="workspace-results-section">
                <header className="workspace-results-header">
                    <h1 className="workspace-results-heading">Filters</h1>
                    <p className="workspace-results-subheading">Customize which data is included in your results.</p>
                </header>

                <section className="workspace-filter-list">
                    <SidebarListState
                        isLoading={filtersIsLoading}
                        error={filtersError}
                        isEmpty={!filters || filters.length === 0}

                        loadingTitle="Loading filters..."
                        loadingDescription="Currently snooping around the backend..."

                        emptyTitle="No filters found"
                        emptyDescription="Create a filter in the Variables section."
                    >
                        {filters?.map((filter) => (
                            <DatasetFilter
                                key={filter.filter_id}
                                filter={filter}
                                dataset={activeDataset}
                            />
                        ))}
                    </SidebarListState>
                </section>
            </section>

            <section className="workspace-results-section">
                <header className="workspace-results-header">
                    <h1 className="workspace-results-heading">Results</h1>
                    <p className="workspace-results-subheading">A summary of your data, and what it might mean.</p>
                </header>

                <section className="workspace-result-list">
                    {operationResults?.map((operationResult) => (
                        <OperationResult
                            key={operationResult.operation_result_id}
                            operationResult={operationResult}
                        />
                    ))}

                    <div
                        className="operation-result-add"
                        onClick={() => setModalOpen(
                            uiModalIds.addOperation,
                            true
                        )}
                    >
                        <span className="operation-result-add-icon">
                            <FontAwesomeIcon icon={faPlus} />
                        </span>

                        <h1>Add operation</h1>
                        <p>Choose another operation to run on your datasets, matrices, and vectors.</p>
                    </div>
                </section>
            </section>
        </main>
    </>
}