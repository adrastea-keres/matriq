import "./DatasetsSection.css";

import {useDatasets, useDeleteDataset} from "../../../../hooks/use-datasets.ts";
import {Badge} from "../../../utils/Badge/Badge.tsx";
import {RadioInput} from "../../../utils/Input/Input.tsx";
import SidebarListState from "../../../utils/SidebarListState/SidebarListState.tsx";
import ResourceRow from "../components/ResourceRow/ResourceRow.tsx";
import WorkspaceSidebarSection from "../components/WorkspaceSidebarSection/WorkspaceSidebarSection.tsx";

export default function DatasetsSection() {
    // Used to display the list of uploaded datasets.
    const {
        data: datasets,
        isLoading,
        error,
        activeDatasetId,
        setActiveDatasetId,
    } = useDatasets();


    // Dataset deletion logic
    const deleteDatasetMutation = useDeleteDataset();

    function handleDelete(datasetId: string) {
        deleteDatasetMutation.mutate({
            dataset_id: datasetId,
        });
    }



    return <WorkspaceSidebarSection
        className="datasets"
        title="Datasets"
        count={datasets?.length ?? 0}
    >
        <SidebarListState
            isLoading={isLoading}
            error={error}
            isEmpty={!datasets || datasets.length === 0}

            loadingTitle="Loading datasets..."
            loadingDescription="Currently snooping around the backend..."

            emptyTitle="No datasets found"
            emptyDescription="Please upload a dataset first."
        >

            {datasets?.map((dataset) => (
                <ResourceRow
                    key={dataset.dataset_id}
                    className="dataset"
                    bodyClassName="dataset-body"
                    onDelete={() => handleDelete(dataset.dataset_id)}
                    trailing={
                        <div className="dataset-select">
                            <RadioInput
                                name="active-dataset"
                                checked={activeDatasetId === dataset.dataset_id}
                                onChange={() => setActiveDatasetId(dataset.dataset_id)}
                            />
                        </div>
                    }
                >

                    <h1 className="dataset-details-top">
                        <span className="dataset-title">
                            {dataset.title}
                        </span>

                        <Badge className="dataset-format" variant="primary-s1">
                            {dataset.metadata.format.toUpperCase()}
                        </Badge>
                    </h1>

                    <div className="dataset-details-bottom">
                        <span>{dataset.metadata.observations} observations</span>
                        <span>•</span>
                        <span>{dataset.metadata.variables.length} variables</span>
                    </div>

                </ResourceRow>
            ))}

        </SidebarListState>
    </WorkspaceSidebarSection>;
}