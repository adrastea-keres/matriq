import {useState} from "react";

import {FontAwesomeIcon} from "@fortawesome/react-fontawesome";
import {faCircleCheck, faCircleUp, faCircleExclamation} from "@fortawesome/free-solid-svg-icons";

import Modal from "../../../../utils/Modal/Modal.tsx";
import {Form, FormSubmit} from "../../../../utils/Form/Form.tsx";
import {useUploadDataset} from "../../../../../hooks/use-datasets.ts";
import Banner from "../../../../utils/Banner/Banner.tsx";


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
    const [file, setFile] = useState<File | null>(null);
    const [title, setTitle] = useState("");

    const uploadDatasetMutation = useUploadDataset();

    function handleSubmit(e: React.MouseEvent<HTMLButtonElement, MouseEvent>) {
        e.preventDefault();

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
        header="Upload Dataset File"
        subHeader="Upload CSV files or Excel spreadsheets; ensure that they are tabular in shape."
        onClose={onClose}
    >
        <Form>
            <input
                type="file"
                className="input-file"
                accept=".csv,.xls,.xlsx"
                onChange={(e) => {
                    const selectedFile = e.target.files?.[0] ?? null;

                    if (selectedFile && !isValidFile(selectedFile)) {
                        setFile(null);
                        return;
                    }

                    setFile(selectedFile);
                }}
            />

            <div className="input-group">
                <div className="input-item">
                    <label htmlFor="file-title">Title:</label>
                    <input
                        className="input-textbox"
                        type="text"
                        id="file-title"
                        placeholder="Title"
                        required
                        value={title}
                        onChange={(e) =>
                            setTitle(e.target.value)
                        }
                    />
                </div>
            </div>

            <FormSubmit
                disabled={!file || !title.trim() || uploadDatasetMutation.isPending}
                onClick={handleSubmit}
            >
                <span className="button-icon">
                    <FontAwesomeIcon icon={faCircleUp} />
                </span>

                <span className="button-text">
                    {
                        uploadDatasetMutation.isPending
                            ? "Uploading..."
                            : "Upload"
                    }
                </span>
            </FormSubmit>
        </Form>

        {uploadDatasetMutation.isSuccess &&
            <Banner
                bannerType="success"
                bannerSize="small"
                icon={faCircleCheck}
                text="Upload successful!"
            />
        }



        {uploadDatasetMutation.isError && (
            <Banner
                bannerType="error"
                bannerSize="small"
                icon={faCircleExclamation}
                text={uploadDatasetMutation.error.message}
            />
        )}
    </Modal>;
}