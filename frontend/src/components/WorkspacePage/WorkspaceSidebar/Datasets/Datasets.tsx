import "./Datasets.css";

import {faXmark} from "@fortawesome/free-solid-svg-icons";
import {FontAwesomeIcon} from "@fortawesome/react-fontawesome";

import {useDatasets, useDeleteDataset} from "../../../../hooks/use-datasets.ts";

export default function Datasets() {
    const {
        data: datasets,
        isLoading,
        error,
        activeDatasetId,
        setActiveDatasetId,
    } = useDatasets();

    const deleteDatasetMutation = useDeleteDataset();

    function handleDelete(datasetId: string) {
        deleteDatasetMutation.mutate({
            dataset_id: datasetId,
        });
    }

    return <section className="workspace-sidebar-section datasets">
        <header className="section-header">
            <h1>Datasets</h1>
            <span className="section-header-count">
                {datasets?.length ?? "0"}
            </span>
        </header>

        <main className="section-body">
            {!datasets || datasets.length === 0 ? (
                <div className="no-content">
                    <h1>No datasets found</h1>
                    <p>Please upload a dataset first.</p>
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
            ) : (
                datasets.map((dataset) => (
                    <div
                        key={dataset.dataset_id}
                        className="dataset"
                    >
                        <button
                            className="dataset-delete button-base"
                            onClick={() => handleDelete(dataset.dataset_id)}
                        >
                            <FontAwesomeIcon icon={faXmark} />
                        </button>

                        <div className="dataset-body">
                            <h1 className="dataset-details-top">
                                <span className="dataset-title">{dataset.title}</span>

                                <span className="dataset-format badge badge-primary-s1">
                                    {dataset.metadata.format.toUpperCase()}
                                </span>
                            </h1>

                            <div className="dataset-details-bottom">
                                    <span>
                                        {dataset.metadata.observations} observations
                                    </span>

                                <span>•</span>

                                <span>
                                        {dataset.metadata.variables.length} variables
                                    </span>
                            </div>
                        </div>

                        <div className="dataset-select">
                            <input
                                type="radio"
                                className="input-radio"
                                name="active-dataset"
                                checked={
                                    activeDatasetId === dataset.dataset_id
                                }
                                onChange={() =>
                                    setActiveDatasetId(dataset.dataset_id)
                                }
                            />
                        </div>
                    </div>
                ))
            )}
        </main>
    </section>
}