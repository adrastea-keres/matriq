import "./VectorsSection.css";

import {useEffect} from "react";
import {useDeleteVector, useVectors} from "../../../../hooks/use-vectors.ts";
import {uiDropdownGroups, useUIStore} from "../../../../stores/uiStore.ts";
import MathDisplay from "../../../utils/MathDisplay/MathDisplay.tsx";
import SidebarListState from "../../../utils/SidebarListState/SidebarListState.tsx";
import {arrayToLatex} from "../../../../utils.ts";
import ResourceDataPreview from "../components/ResourceDataPreview/ResourceDataPreview.tsx";
import ResourceRow from "../components/ResourceRow/ResourceRow.tsx";
import WorkspaceSidebarSection from "../components/WorkspaceSidebarSection/WorkspaceSidebarSection.tsx";



export default function VectorsSection() {
    // State management logic for vector data preview.
    const openDropdownId = useUIStore(
        (state) => state.openDropdowns[uiDropdownGroups.vectors] ?? null,
    );
    const toggleDropdown = useUIStore((state) => state.toggleDropdown);
    const setDropdownOpen = useUIStore((state) => state.setDropdownOpen);

    useEffect(() => () => {
        setDropdownOpen(uiDropdownGroups.vectors, null);
    }, [setDropdownOpen]);


    // Used to display the list of vectors.
    const {
        data: vectors,
        isLoading,
        error,
    } = useVectors();


    // Vector deletion logic
    const deleteVectorMutation = useDeleteVector();

    function handleDelete(vectorId: string) {
        deleteVectorMutation.mutate({
            vector_id: vectorId,
        });
    }



    return <WorkspaceSidebarSection
        className="vectors"
        title="Vectors"
        count={vectors?.length ?? 0}
    >
        <SidebarListState
            isLoading={isLoading}
            error={error}
            isEmpty={!vectors || vectors.length === 0}

            loadingTitle="Loading vectors..."
            loadingDescription="Currently snooping around the backend..."

            emptyTitle="No vectors found"
            emptyDescription="Please create a vector first."
        >

            {vectors?.map((vector) => {
                const anchorName = `--vector-${vector.vector_id}`;

                return <ResourceRow
                    key={vector.vector_id}
                    className="vector"
                    bodyClassName="vector-body"
                    onDelete={() => handleDelete(vector.vector_id)}
                    style={{anchorName}}
                    trailing={
                        <ResourceDataPreview
                            anchorName={anchorName}
                            isOpen={openDropdownId === vector.vector_id}
                            onToggle={() => toggleDropdown(
                                uiDropdownGroups.vectors,
                                vector.vector_id
                            )}
                        >
                            <MathDisplay latex={arrayToLatex(vector.data)} />
                        </ResourceDataPreview>
                    }
                >
                    <h1 className="vector-name">{vector.name}</h1>

                    <div className="vector-details">
                        <span>{vector.data.length} elements</span>
                    </div>
                </ResourceRow>;
            })}

        </SidebarListState>
    </WorkspaceSidebarSection>;
}