import "./Modal.css";
import {FontAwesomeIcon} from "@fortawesome/react-fontawesome";
import {faXmark} from "@fortawesome/free-solid-svg-icons";

interface IModal {
    onClose: () => void;
    header: string | React.ReactNode;
    subHeader?: string | React.ReactNode;
    children: React.ReactNode;
    contentClassName?: string;
}

export default function Modal({
    onClose,
    header,
    subHeader,
    children,
    contentClassName,
}: IModal) {
    return <article className="modal" onClick={onClose}>
        <div
            className={`modal-content ${contentClassName ?? ""}`}
            onClick={(e) => e.stopPropagation()}
        >

            <button className="modal-close" onClick={onClose}>
                <FontAwesomeIcon icon={faXmark} />
            </button>

            <header className="modal-headers">
                <h1 className="modal-header">{header}</h1>
                {subHeader && <h2 className="modal-subheader">{subHeader}</h2>}
            </header>

            {children}
        </div>

    </article>;
}