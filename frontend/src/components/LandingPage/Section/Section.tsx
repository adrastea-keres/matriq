import "./Section.css";
import {Badge} from "../../utils/Badge/Badge.tsx";

interface ISection {
    title: string;
    description: string;
    id: string;
    children: React.ReactNode;
}

export default function Section({
    title,
    description,
    id,
    children,
}: ISection) {
    return <section className="section" id={id}>
        <header className="section-header">
            <Badge as="h3" className="section-header-label" variant="accent">
                {title}
            </Badge>

            <p className="section-header-description">
                {description}
            </p>
        </header>

        {children}
    </section>
}