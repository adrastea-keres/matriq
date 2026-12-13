import {useState} from "react";

import {FontAwesomeIcon} from "@fortawesome/react-fontawesome";
import {
    faCircleCheck,
    faCircleExclamation,
    faCirclePlus,
    faArrowTrendUp,
} from "@fortawesome/free-solid-svg-icons";
import {faMatrix} from "@fortawesome/free-brands-svg-icons";

import Modal from "../../../../utils/Modal/Modal.tsx";
import {Form, FormSubmit} from "../../../../utils/Form/Form.tsx";

import {useCreateMatrix} from "../../../../../hooks/use-matrices.ts";
import {useWorkspaceSidebarStore} from "../../../../../stores/workspaceSidebarStore.ts";
import {useCreateVector} from "../../../../../hooks/use-vectors.ts";
import {Button} from "../../../../utils/Button/Button.tsx";
import Banner from "../../../../utils/Banner/Banner.tsx";


interface IInputSourceModal {
    onClose: () => void;
}

export default function MatrixVectorInputSourceModal({onClose}: IInputSourceModal) {
    const [values, setValues] = useState("");
    const [name, setName] = useState("");

    const currentMatrixVector = useWorkspaceSidebarStore(
        (state) => state.currentMatrixVector,
    );

    const setCurrentMatrixVector = useWorkspaceSidebarStore(
        (state) => state.setCurrentMatrixVector,
    );

    const createMatrixMutation = useCreateMatrix();
    const createVectorMutation = useCreateVector();

    function handleSubmit(e: React.MouseEvent<HTMLButtonElement, MouseEvent>) {
        e.preventDefault();

        if (!name.trim()) return;

        const mutation =
            currentMatrixVector === 'matrix'
                ? createMatrixMutation
                : createVectorMutation;

        mutation.mutate(
            {
                name: name.trim(),
                data: values,
            },
            {
                onSuccess: () => {
                    setValues("");
                    setName("");
                },
            }
        );
    }



    return <Modal
        header={`Define ${currentMatrixVector === 'matrix' ? "Matrix" : "Vector"}`}
        subHeader={currentMatrixVector === 'matrix'
            ? "Create a matrix for operations; ensure inputted values are comma-separated and separated into lines."
            : "Create a vector for operations; ensure inputted values are comma-separated."
        }
        onClose={onClose}
    >
        <Form>
            <div className="button-group">
                <Button
                    className={
                        `button-group-item
                        ${currentMatrixVector === 'matrix' ? 'active' : ''}`
                    }
                    onClick={(e) => {
                        e.preventDefault();
                        setCurrentMatrixVector('matrix');
                    }}
                >
                    <FontAwesomeIcon className="button-group-item-icon" icon={faMatrix} />
                    Matrix
                </Button>

                <Button
                    className={
                        `button-group-item
                        ${currentMatrixVector === 'vector' ? 'active' : ''}`
                    }
                    onClick={(e) => {
                        e.preventDefault();
                        setCurrentMatrixVector('vector');
                    }}
                >
                    <FontAwesomeIcon className="button-group-item-icon" icon={faArrowTrendUp} />
                    Vector
                </Button>
            </div>

            <div className="input-group">
                <div className="input-item">
                    <label htmlFor="name">
                        {currentMatrixVector === 'matrix' ? 'Matrix ' : 'Vector '}
                        name:
                    </label>
                    <input
                        className="input-textbox"
                        type="text"
                        id="name"
                        placeholder="Name"
                        required
                        value={name}
                        onChange={(e) =>
                            setName(e.target.value)
                        }
                    />
                </div>

                <div className="input-item">
                    <label htmlFor="values">Enter values (comma-separated):</label>
                    <textarea
                        className="input-textarea"
                        id="values"
                        placeholder="1, 2, 3, ..."
                        value={values}
                        onChange={(e) =>
                            setValues(e.target.value)
                        }
                    />
                </div>
            </div>

            <FormSubmit
                disabled={!name.trim() || createMatrixMutation.isPending || createVectorMutation.isPending}
                onClick={handleSubmit}
            >
                <span className="button-icon">
                    <FontAwesomeIcon icon={faCirclePlus} />
                </span>

                <span className="button-text">
                    {
                        createMatrixMutation.isPending || createVectorMutation.isPending
                            ? "Creating..."
                            : "Create"
                    }
                </span>

            </FormSubmit>
        </Form>

        {currentMatrixVector === 'matrix' ? (
            <>
                {createMatrixMutation.isSuccess && (
                    <Banner
                        bannerType="success"
                        bannerSize="small"
                        icon={faCircleCheck}
                        text="Matrix creation successful!"
                    />
                )}

                {createMatrixMutation.isError && (
                    <Banner
                        bannerType="error"
                        bannerSize="small"
                        icon={faCircleExclamation}
                        text={`${createMatrixMutation.error.message} or failed to parse matrix
                        (only commas, spaces, and numerical characters are allowed; ensure rows are separated by line)`}
                    />
                )}
            </>
        ) : (
            <>
                {createVectorMutation.isSuccess && (
                    <Banner
                        bannerType="success"
                        bannerSize="small"
                        icon={faCircleCheck}
                        text="Vector creation successful!"
                    />
                )}

                {createVectorMutation.isError && (
                    <Banner
                        bannerType="error"
                        bannerSize="small"
                        icon={faCircleExclamation}
                        text={`${createVectorMutation.error.message} or failed to parse vector
                        (only commas, spaces, and numerical characters are allowed; ensure no trailing commas)`}
                    />
                )}
            </>
        )}
    </Modal>;
}