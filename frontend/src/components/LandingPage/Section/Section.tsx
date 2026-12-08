import "./Section.css";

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
            <h3 className="section-header-label badge badge-accent">
                {title}
            </h3>

            <p className="section-header-description">
                {description}
            </p>
        </header>

        {children}
    </section>
}