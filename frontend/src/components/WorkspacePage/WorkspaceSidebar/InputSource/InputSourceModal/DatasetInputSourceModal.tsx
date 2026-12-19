import {useState} from "react";

import {FontAwesomeIcon} from "@fortawesome/react-fontawesome";
import {faCircleCheck, faCircleUp, faCircleExclamation} from "@fortawesome/free-solid-svg-icons";

import Modal from "../../../../utils/Modal/Modal.tsx";
import {Form, FormSubmit} from "../../../../utils/Form/Form.tsx";
import {useUploadDataset} from "../../../../../hooks/use-datasets.ts";
import Banner from "../../../../utils/Banner/Banner.tsx";
import {FormField} from "../../../../utils/Form/FormField.tsx";
import {FileInput, TextBox} from "../../../../utils/Input/Input.tsx";
import {getRequestErrorMessage} from "../../../../../utils.ts";


interface IInputSourceModal {
    onClose: () => void;
}


const allowedExtensions = [".csv", ".xls", ".xlsx"];

function isValidFile(file: File) {
    return allowedExtensions.some((ext) =>
        file.name.toLowerCase().endsWith(ext)
    );
}

export default function DatasetInputSourceModal({onClose}: IInputSourceModal) {
    // Form state
    const [file, setFile] = useState<File | null>(null);
    const [title, setTitle] = useState("");
    const [fileError, setFileError] = useState<string | null>(null);


    // Dataset upload logic
    const uploadDatasetMutation = useUploadDataset();

    function handleSubmit(e: React.SubmitEvent<HTMLFormElement>) {
        e.preventDefault();
        uploadDatasetMutation.reset();

        if (!file || !title.trim()) return;

        uploadDatasetMutation.mutate(
            {
                dataset_file: file,
                title: title.trim(),
            },
            {
                onSuccess: () => {
                    setFile(null);
                    setTitle("");
                },
            }
        );
    }



    return <Modal
        header="Upload dataset"
        subHeader="Choose a CSV or Excel file containing tabular data."
        onClose={onClose}
    >
        <Form onSubmit={handleSubmit}>
            <div className="input-group">
                <FormField htmlFor="dataset-file" label="Dataset file:">
                    <FileInput
                        id="dataset-file"
                        accept=".csv,.xls,.xlsx"
                        required
                        onChange={(e) => {
                            uploadDatasetMutation.reset();
                            const selectedFile = e.target.files?.[0] ?? null;

                            if (selectedFile && !isValidFile(selectedFile)) {
                                e.target.value = "";
                                setFile(null);
                                setFileError("Choose a CSV or Excel file (.csv, .xls, or .xlsx).");
                                return;
                            }

                            setFile(selectedFile);
                            setFileError(null);
                        }}
                    />
                </FormField>

                <FormField htmlFor="file-title" label="Dataset title:">
                    <TextBox
                        type="text"
                        id="file-title"
                        placeholder="e.g. Study results"
                        required
                        value={title}
                        onChange={(e) => {
                            uploadDatasetMutation.reset();
                            setTitle(e.target.value)
                        }}
                    />
                </FormField>
            </div>

            <FormSubmit
                disabled={
                    !file
                    || !title.trim()
                    || uploadDatasetMutation.isPending
                }
            >
                <span className="button-icon">
                    <FontAwesomeIcon icon={faCircleUp} />
                </span>

                <span className="button-text">
                    {
                        uploadDatasetMutation.isPending
                            ? "Uploading..."
                            : "Upload dataset"
                    }
                </span>
            </FormSubmit>
        </Form>

        {uploadDatasetMutation.isSuccess &&
            <Banner
                bannerType="success"
                bannerSize="small"
                icon={faCircleCheck}
                text="Dataset uploaded successfully."
            />
        }

        {fileError && (
            <Banner
                bannerType="error"
                bannerSize="small"
                icon={faCircleExclamation}
                text={fileError}
            />
        )}



        {uploadDatasetMutation.isError && (
            <Banner
                bannerType="error"
                bannerSize="small"
                icon={faCircleExclamation}
                text={getRequestErrorMessage(
                    uploadDatasetMutation.error,
                    "uploading the dataset",
                )}
            />
        )}
    </Modal>;
}