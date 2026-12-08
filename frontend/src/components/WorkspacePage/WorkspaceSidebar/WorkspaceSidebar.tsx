import "./WorkspaceSidebar.css";
import InputSource from "./InputSource/InputSource.tsx";
import Datasets from "./Datasets/Datasets.tsx";

import {faFilter} from "@fortawesome/free-solid-svg-icons";
import {FontAwesomeIcon} from "@fortawesome/react-fontawesome";

export default function WorkspaceSidebar() {
    return <aside className="workspace-sidebar">
        <InputSource />

        <Datasets />

        <section className="workspace-sidebar-section">
            <header className="section-header">
                <div className="section-header-details">
                    <h1>Variables</h1>
                    <span className="section-header-count">5</span>
                </div>

                <span className="section-filter">
                    <FontAwesomeIcon icon={faFilter} />
                </span>
            </header>
        </section>

        <section className="workspace-sidebar-section">
            <header className="section-header">
                <h1>Analysis Items</h1>
                <span className="section-header-count">5</span>
            </header>
        </section>
    </aside>
}