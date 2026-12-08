import "./Datasets.css";
import {faFileCsv} from "@fortawesome/free-solid-svg-icons";
import {FontAwesomeIcon} from "@fortawesome/react-fontawesome";

export default function Datasets() {
    return <section className="workspace-sidebar-section datasets">
        <header className="section-header">
            <h1>Datasets</h1>
            <span className="section-header-count">5</span>
        </header>

        <main className="section-body">
            {/*<div className="no-content">*/}
            {/*    <h1>No datasets found</h1>*/}
            {/*    <p>Please upload a dataset first.</p>*/}
            {/*</div>*/}

            <div className="dataset">
                <div className="dataset-icon">
                    <FontAwesomeIcon icon={faFileCsv} />
                </div>

                <div className="dataset-body">
                    <h1 className="dataset-title">student_performance_example.csv</h1>

                    <div className="dataset-details">
                        <span className="dataset-observation-count">6 observations</span>
                        <span className="dataset-variable-count">5 variables</span>
                    </div>
                </div>

                <div className="dataset-select">
                    <input type="radio" className="button-base button-radio" />
                </div>
            </div>
        </main>
    </section>
}