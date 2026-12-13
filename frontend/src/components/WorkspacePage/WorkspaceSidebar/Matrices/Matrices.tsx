import "./Matrices.css";

import {useState} from "react";
import {useDeleteMatrix, useMatrices} from "../../../../hooks/use-matrices.ts";

import {FontAwesomeIcon} from "@fortawesome/react-fontawesome";
import {faXmark} from "@fortawesome/free-solid-svg-icons";

import MathDisplay from "../../../utils/MathDisplay/MathDisplay.tsx";
import {Button} from "../../../utils/Button/Button.tsx";

type MathArray = number[] | number[][];

export function arrayToLatex(array: MathArray, precision?: number): string {
    const rows = Array.isArray(array[0])
        ? array as number[][]
        : (array as number[]).map(value => [value]);

    const body = rows
        .map(row =>
            row.map(value =>
                precision !== undefined
                    ? value.toFixed(precision)
                    : String(value)
            ).join(" & ")
        )
        .join(" \\\\ ");

    return `\\begin{bmatrix}${body}\\end{bmatrix}`;
}



export default function Matrices() {
    const [openDropdownId, setOpenDropdownId] = useState<string | null>(null);
    const toggleDropdown = (dropdownId: string) => {
        setOpenDropdownId(prev => prev === dropdownId ? null : dropdownId);
    }

    const {
        data: matrices,
        isLoading,
        error,
    } = useMatrices();

    const deleteMatrixMutation = useDeleteMatrix();

    function handleDelete(matrixId: string) {
        deleteMatrixMutation.mutate({
            matrix_id: matrixId,
        });
    }

    return <section className="workspace-sidebar-section matrices">
        <header className="section-header">
            <h1>Matrices</h1>
            <span className="section-header-count">
                {matrices?.length ?? "0"}
            </span>
        </header>

        <main className="section-body">
            {!matrices || matrices.length === 0 ? (
                <div className="no-content">
                    <h1>No matrices found</h1>
                    <p>Please create a matrix first.</p>
                </div>
            ) : isLoading ? (
                <div className="no-content">
                    <h1>Loading matrices...</h1>
                    <p>Currently snooping around the backend...</p>
                </div>
            ) : error ? (
                <div className="no-content">
                    <h1>Something went wrong :(</h1>
                    <p>{error.message}.</p>
                </div>
            ) : (
                matrices.map((matrix) => {
                    const anchorId: string = `--matrix-${matrix.matrix_id}`;

                    return <div
                        key={matrix.matrix_id}
                        style={{
                            anchorName: anchorId,
                        }}
                        className="matrix"
                    >
                        <button
                            className="matrix-delete button-base"
                            onClick={() => handleDelete(matrix.matrix_id)}
                        >
                            <FontAwesomeIcon icon={faXmark} />
                        </button>

                        <div className="matrix-body">
                            <h1 className="matrix-name">
                                {matrix.name}
                            </h1>

                            <div className="matrix-details">
                                <span>
                                    {matrix.data[0].length} columns
                                </span>

                                <span>•</span>

                                <span>
                                    {matrix.data.length} rows
                                </span>
                            </div>
                        </div>

                        <Button
                            className="matrix-data-view"
                            buttonType="primary"
                            buttonSize="small"
                            onClick={() => toggleDropdown(matrix.matrix_id)}
                        >
                            View
                        </Button>

                        {openDropdownId === matrix.matrix_id && (
                            <div
                                style={{
                                    positionAnchor: anchorId,
                                }}
                                className="matrix-data-panel"
                            >
                                <MathDisplay latex={arrayToLatex(matrix.data)} />
                            </div>
                        )}
                    </div>
                })
            )}
        </main>
    </section>
}