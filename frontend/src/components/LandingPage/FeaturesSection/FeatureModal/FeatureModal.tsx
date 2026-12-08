import "./FeatureModal.css";
import {faXmark} from "@fortawesome/free-solid-svg-icons";
import {FontAwesomeIcon} from "@fortawesome/react-fontawesome";

export default function FeatureModal({
    feature,
    onClose
}) {
    if (!feature) return null;

    return (
        <article className="feature-modal-overlay" onClick={onClose}>
            <div
                className="feature-modal-content"
                onClick={(e) => e.stopPropagation()}
            >

                <button className="feature-modal-close" onClick={onClose}>
                    <FontAwesomeIcon icon={faXmark} />
                </button>

                <h2>{feature.title}</h2>
                <img src={feature.image} alt={feature.title} />
                <p>{feature.description}</p>

            </div>
        </article>
    );
};