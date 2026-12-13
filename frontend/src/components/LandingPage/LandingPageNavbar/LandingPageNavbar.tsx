import "./LandingPageNavbar.css";
import {LinkButton} from "../../utils/Button/Button.tsx";

type NavbarListItem = {
    text: string,
    isActive: boolean,
    href: string,
    additionalClasses: string,
}

export default function LandingPageNavbar() {
    const navbarListItems: NavbarListItem[] = [
        {
            text: "MatriQ",
            isActive: true,
            href: "/",
            additionalClasses: "",
        },
        {
            text: "Features",
            isActive: false,
            href: "/#features",
            additionalClasses: "",
        },
        {
            text: "About Us",
            isActive: false,
            href: "/#about-us",
            additionalClasses: "",
        },
    ];

    return <nav className="navbar">
        <ul className="navbar-list">
            <li className="navbar-list-logo">
                <img src="/matriq-logo-light.svg" alt="MatriQ Logo"/>
            </li>

            {navbarListItems.map((navbarListItem: NavbarListItem, index: number) => (
                <li
                    key={index}
                    className={`navbar-list-item ${navbarListItem.isActive ?? "active"}`}
                >
                    <a
                        href={navbarListItem.href}
                        className={navbarListItem.additionalClasses}
                    >
                        {navbarListItem.text}
                    </a>
                </li>
            ))}

            <LinkButton
                className="navbar-list-item"
                buttonType="primary-inverse"
                href={"/workspace/"}
            >
                Get Started
            </LinkButton>
        </ul>
    </nav>
}