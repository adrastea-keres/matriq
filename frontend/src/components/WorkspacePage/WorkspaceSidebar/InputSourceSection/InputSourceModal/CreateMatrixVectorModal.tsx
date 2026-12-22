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
import Banner from "../../../../utils/Banner/Banner.tsx";
import {ButtonGroup, ButtonGroupItem} from "../../../../utils/ButtonGroup/ButtonGroup.tsx";
import {FormField} from "../../../../utils/Form/FormField.tsx";
import {TextAreaInput, TextBoxInput} from "../../../../utils/Input/Input.tsx";
import {getRequestErrorMessage} from "../../../../../utils.ts";


interface IInputSourceModal {
    onClose: () => void;
}

function parseCommaSeparatedNumbers(input: string): number[] | null {
    const values = input.split(",").map((value) => value.trim());
    const numberPattern = /^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$/;

    if (values.some((value) => !numberPattern.test(value))) return null;

    const numbers = values.map(Number);
    return numbers.every(Number.isFinite) ? numbers : null;
}

export default function CreateMatrixVectorModal({onClose}: IInputSourceModal) {
    // Form state
    const [values, setValues] = useState("");
    const [name, setName] = useState("");
    const [formError, setFormError] = useState<string | null>(null);



    // State management logic for matrix/vector selection.
    const currentMatrixVector = useWorkspaceSidebarStore(
        (state) => state.currentMatrixVector,
    );

    const setCurrentMatrixVector = useWorkspaceSidebarStore(
        (state) => state.setCurrentMatrixVector,
    );


    // Matrix/vector creation logic
    const createMatrixMutation = useCreateMatrix();
    const createVectorMutation = useCreateVector();

    function clearErrors() {
        setFormError(null);
        createMatrixMutation.reset();
        createVectorMutation.reset();
    }

    function handleSubmit(e: React.SubmitEvent<HTMLFormElement>) {
        e.preventDefault();
        clearErrors();

        if (!name.trim()) {
            setFormError(`Enter a name for this ${currentMatrixVector}.`);
            return;
        }

        const trimmedValues = values.trim();

        if (!trimmedValues) {
            setFormError(`Enter values for this ${currentMatrixVector}.`);
            return;
        }

        if (currentMatrixVector === "vector") {
            if (!parseCommaSeparatedNumbers(trimmedValues)) {
                setFormError("Enter finite numbers separated by commas for the vector.");
                return;
            }
        } else {
            const rows = trimmedValues
                .split(/\r?\n/)
                .map(parseCommaSeparatedNumbers);

            if (rows.some((row) => row === null)) {
                setFormError(
                    "Enter finite numbers separated by commas, with each matrix row on a new line.",
                );
                return;
            }

            const columnCount = rows[0]?.length;

            if (rows.some((row) => row?.length !== columnCount)) {
                setFormError("Make sure every matrix row has the same number of values.");
                return;
            }
        }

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
        header={`Create ${
            currentMatrixVector === 'matrix'
                ? "matrix"
                : "vector"
        }`}
        subHeader={currentMatrixVector === 'matrix'
            ? "Enter numeric values separated by commas, with each row on a new line."
            : "Enter numeric values separated by commas."
        }
        onClose={onClose}
    >
        <Form onSubmit={handleSubmit}>
            <FormField label="Resource type:">
                <ButtonGroup>
                    <ButtonGroupItem
                        active={currentMatrixVector === 'matrix'}
                        onClick={() => {
                            setCurrentMatrixVector('matrix');
                            clearErrors();
                        }}
                    >
                        <FontAwesomeIcon className="button-group-item-icon" icon={faMatrix} />
                        Matrix
                    </ButtonGroupItem>

                    <ButtonGroupItem
                        active={currentMatrixVector === 'vector'}
                        onClick={() => {
                            setCurrentMatrixVector('vector');
                            clearErrors();
                        }}
                    >
                        <FontAwesomeIcon className="button-group-item-icon" icon={faArrowTrendUp} />
                        Vector
                    </ButtonGroupItem>
                </ButtonGroup>
            </FormField>

            <div className="input-group">
                <FormField
                    htmlFor="name"
                    label={`${
                        currentMatrixVector === 'matrix'
                            ? "Matrix"
                            : "Vector"
                    } name:`}
                >

                    <TextBoxInput
                        type="text"
                        id="name"
                        placeholder={currentMatrixVector === 'matrix'
                            ? "e.g. Covariance matrix"
                            : "e.g. Feature vector"
                        }
                        required
                        value={name}
                        onChange={(e) => {
                            setName(e.target.value);
                            clearErrors();
                        }}
                    />

                </FormField>

                <FormField
                    htmlFor="values"
                    label={
                        currentMatrixVector === 'matrix'
                            ? "Matrix values:"
                            : "Vector values:"
                    }
                >

                    <TextAreaInput
                        id="values"
                        placeholder={
                            currentMatrixVector === 'matrix'
                                ? "1, 2, 3\n4, 5, 6"
                                : "1, 2, 3"
                        }
                        value={values}
                        onChange={(e) => {
                            setValues(e.target.value);
                            clearErrors();
                        }}
                    />

                </FormField>
            </div>

            <FormSubmit
                disabled={
                    !name.trim()
                    || createMatrixMutation.isPending
                    || createVectorMutation.isPending
                }
            >
                <span className="button-icon">
                    <FontAwesomeIcon icon={faCirclePlus} />
                </span>

                <span className="button-text">
                    {
                        createMatrixMutation.isPending || createVectorMutation.isPending
                            ? "Creating..."
                            : `Create ${currentMatrixVector}`
                    }
                </span>

            </FormSubmit>
        </Form>

        {formError && (
            <Banner
                variant="error"
                size="small"
                icon={faCircleExclamation}
                text={formError}
            />
        )}

        {currentMatrixVector === 'matrix' ? (
            <>
                {createMatrixMutation.isSuccess && (
                    <Banner
                        variant="success"
                        size="small"
                        icon={faCircleCheck}
                        text="Matrix created successfully."
                    />
                )}

                {createMatrixMutation.isError && (
                    <Banner
                        variant="error"
                        size="small"
                        icon={faCircleExclamation}
                        text={getRequestErrorMessage(
                            createMatrixMutation.error,
                            "creating the matrix",
                        )}
                    />
                )}
            </>
        ) : (
            <>
                {createVectorMutation.isSuccess && (
                    <Banner
                        variant="success"
                        size="small"
                        icon={faCircleCheck}
                        text="Vector created successfully."
                    />
                )}

                {createVectorMutation.isError && (
                    <Banner
                        variant="error"
                        size="small"
                        icon={faCircleExclamation}
                        text={getRequestErrorMessage(
                            createVectorMutation.error,
                            "creating the vector",
                        )}
                    />
                )}
            </>
        )}
    </Modal>;
}