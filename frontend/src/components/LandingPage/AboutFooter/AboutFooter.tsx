import "./AboutFooter.css";
import {faAt, faLocationDot, faPhone} from "@fortawesome/free-solid-svg-icons";
import {FontAwesomeIcon} from "@fortawesome/react-fontawesome";
import {Badge} from "../../utils/Badge/Badge.tsx";

export default function AboutFooter() {
    return <footer className="about-footer">
        <header className="footer-header">
            <span className="footer-image">
                <img src="/matriq-logo-dark.svg" alt="MatriQ"/>
            </span>

            <ul className="footer-list">
                <li className="footer-list-item active">
                    <a href="/">MatriQ</a>
                </li>

                <li className="footer-list-item">
                    <a href="/#features">Features</a>
                </li>

                <li className="footer-list-item">
                    <a href="/#about-us">About Us</a>
                </li>
            </ul>
        </header>

        <section className="footer-body">
            <Badge variant="accent">Contact us:</Badge>

            <div className="footer-contact">
                <FontAwesomeIcon className="footer-contact-icon" icon={faAt} />

                <span className="footer-contact-details">
                    Email: voncarldominicescobio@gmail.com
                </span>
            </div>
            <div className="footer-contact">
                <FontAwesomeIcon className="footer-contact-icon" icon={faPhone} />

                <span className="footer-contact-details">
                    Mobile phone no.: +63 976 363 2665
                </span>
            </div>
            <div className="footer-contact">
                <FontAwesomeIcon className="footer-contact-icon" icon={faLocationDot} />

                <span className="footer-contact-details">
                    Address: PUP A. Mabini Campus, Anonas Street, Sta. Mesa, Manila, 1016 Metro Manila
                </span>
            </div>
        </section>

        <span className="footer-divider" />

        <footer className="footer-footer">
            @ 2026 MatriQ. All Rights Reserved.
        </footer>
    </footer>
}