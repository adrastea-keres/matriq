import "./Vectors.css";

import {useState} from "react";
import {useDeleteVector, useVectors} from "../../../../hooks/use-vectors.ts";

import {FontAwesomeIcon} from "@fortawesome/react-fontawesome";
import {faXmark} from "@fortawesome/free-solid-svg-icons";

import MathDisplay from "../../../utils/MathDisplay/MathDisplay.tsx";
import {Button} from "../../../utils/Button/Button.tsx";
import {arrayToLatex} from "../Matrices/Matrices.tsx";



export default function Vectors() {
    const [openDropdownId, setOpenDropdownId] = useState<string | null>(null);
    const toggleDropdown = (dropdownId: string) => {
        setOpenDropdownId(prev => prev === dropdownId ? null : dropdownId);
    }

    const {
        data: vectors,
        isLoading,
        error,
    } = useVectors();

    const deleteVectorMutation = useDeleteVector();

    function handleDelete(vectorId: string) {
        deleteVectorMutation.mutate({
            vector_id: vectorId,
        });
    }

    return <section className="workspace-sidebar-section vectors">
        <header className="section-header">
            <h1>Vectors</h1>
            <span className="section-header-count">
                {vectors?.length ?? "0"}
            </span>
        </header>

        <main className="section-body">
            {!vectors || vectors.length === 0 ? (
                <div className="no-content">
                    <h1>No vectors found</h1>
                    <p>Please create a vector first.</p>
                </div>
            ) : isLoading ? (
                <div className="no-content">
                    <h1>Loading vectors...</h1>
                    <p>Currently snooping around the backend...</p>
                </div>
            ) : error ? (
                <div className="no-content">
                    <h1>Something went wrong :(</h1>
                    <p>{error.message}.</p>
                </div>
            ) : (
                vectors.map((vector) => {
                    const anchorId: string = `--vector-${vector.vector_id}`;

                    return <div
                        key={vector.vector_id}
                        style={{
                            anchorName: anchorId,
                        }}
                        className="vector"
                    >
                        <button
                            className="vector-delete button-base"
                            onClick={() => handleDelete(vector.vector_id)}
                        >
                            <FontAwesomeIcon icon={faXmark} />
                        </button>

                        <div className="vector-body">
                            <h1 className="vector-name">
                                {vector.name}
                            </h1>

                            <div className="vector-details">
                                <span>
                                    {vector.data.length} elements
                                </span>
                            </div>
                        </div>

                        <Button
                            className="vector-data-view"
                            buttonType="primary"
                            buttonSize="small"
                            onClick={() => toggleDropdown(vector.vector_id)}
                        >
                            View
                        </Button>

                        {openDropdownId === vector.vector_id && (
                            <div
                                style={{
                                    positionAnchor: anchorId,
                                }}
                                className="vector-data-panel"
                            >
                                <MathDisplay latex={arrayToLatex(vector.data)} />
                            </div>
                        )}
                    </div>
                })
            )}
        </main>
    </section>
}