import "./MatricesSection.css";

import {useEffect} from "react";
import {useDeleteMatrix, useMatrices} from "../../../../hooks/use-matrices.ts";
import {uiDropdownGroups, useUIStore} from "../../../../stores/uiStore.ts";
import MathDisplay from "../../../utils/MathDisplay/MathDisplay.tsx";
import SidebarListState from "../../../utils/SidebarListState/SidebarListState.tsx";
import {arrayToLatex} from "../../../../utils.ts";
import ResourceDataPreview from "../components/ResourceDataPreview/ResourceDataPreview.tsx";
import ResourceRow from "../components/ResourceRow/ResourceRow.tsx";
import WorkspaceSidebarSection from "../components/WorkspaceSidebarSection/WorkspaceSidebarSection.tsx";

export default function MatricesSection() {
    // State management logic for matrix data preview.
    const openDropdownId = useUIStore(
        (state) => state.openDropdowns[uiDropdownGroups.matrices] ?? null,
    );
    const toggleDropdown = useUIStore((state) => state.toggleDropdown);
    const setDropdownOpen = useUIStore((state) => state.setDropdownOpen);

    useEffect(() => () => {
        setDropdownOpen(uiDropdownGroups.matrices, null);
    }, [setDropdownOpen]);



    // Used to display the list of matrices.
    const {
        data: matrices,
        isLoading,
        error,
    } = useMatrices();


    // Matrix deletion logic
    const deleteMatrixMutation = useDeleteMatrix();

    function handleDelete(matrixId: string) {
        deleteMatrixMutation.mutate({
            matrix_id: matrixId,
        });
    }



    return <WorkspaceSidebarSection
        className="matrices"
        title="Matrices"
        count={matrices?.length ?? 0}
    >
        <SidebarListState
            isLoading={isLoading}
            error={error}
            isEmpty={!matrices || matrices.length === 0}

            loadingTitle="Loading matrices..."
            loadingDescription="Currently snooping around the backend..."

            emptyTitle="No matrices found"
            emptyDescription="Please create a matrix first."
        >

            {matrices?.map((matrix) => {
                const anchorName = `--matrix-${matrix.matrix_id}`;

                return <ResourceRow
                    key={matrix.matrix_id}
                    className="matrix"
                    bodyClassName="matrix-body"
                    onDelete={() => handleDelete(matrix.matrix_id)}
                    style={{anchorName}}
                    trailing={
                        <ResourceDataPreview
                            anchorName={anchorName}
                            isOpen={openDropdownId === matrix.matrix_id}
                            onToggle={() => toggleDropdown(
                                uiDropdownGroups.matrices,
                                matrix.matrix_id
                            )}
                        >
                            <MathDisplay latex={arrayToLatex(matrix.data)} />
                        </ResourceDataPreview>
                    }
                >
                    <h1 className="matrix-name">{matrix.name}</h1>

                    <div className="matrix-details">
                        <span>{matrix.data.length} rows</span>
                        <span>•</span>
                        <span>{matrix.data[0]?.length ?? 0} columns</span>
                    </div>
                </ResourceRow>;
            })}

        </SidebarListState>
    </WorkspaceSidebarSection>;
}