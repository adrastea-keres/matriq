import "./InputSource.css";
import {faMatrix} from "@fortawesome/free-brands-svg-icons";
import {FontAwesomeIcon} from "@fortawesome/react-fontawesome";
import {faTable} from "@fortawesome/free-solid-svg-icons";
import {faCircleUp} from "@fortawesome/free-regular-svg-icons";

export default function InputSource() {
    return <section className="workspace-sidebar-section input-source">
        <header className="section-header">
            <h1>Input Source</h1>
        </header>

        <div className="input-source-select-group">
            <button className="input-source-select button-base active">
                <FontAwesomeIcon className="icon" icon={faTable} />
                Dataset
            </button>

            <button className="input-source-select button-base">
                <FontAwesomeIcon className="icon" icon={faMatrix} />
                Matrix/Vector
            </button>
        </div>

        <div className="input-source-upload">
            <button className="input-source-upload-button button-base button-primary">
                <FontAwesomeIcon className="icon" icon={faCircleUp} />
                Upload
            </button>
            <span className="input-source-upload-note">CSV · XLSX</span>
        </div>
    </section>;
}