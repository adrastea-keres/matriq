import "./WorkspaceSidebarSection.css";

interface IWorkspaceSidebarSection {
    title: string;
    count?: React.ReactNode;
    action?: React.ReactNode;
    className?: string;
    children: React.ReactNode;
}

export default function WorkspaceSidebarSection({
    title,
    count,
    action,
    className,
    children,
}: IWorkspaceSidebarSection) {
    return <section className={`workspace-sidebar-section ${className ?? ""}`}>
        <header className="section-header">
            <div className="section-header-details">
                <h1>{title}</h1>

                {count !== undefined && (
                    <span className="section-header-count">{count}</span>
                )}
            </div>

            {action}
        </header>

        <div className="section-body">
            {children}
        </div>
    </section>;
}