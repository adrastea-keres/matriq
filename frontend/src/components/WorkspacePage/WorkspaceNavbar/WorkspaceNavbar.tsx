import "./WorkspaceNavbar.css";

export default function WorkspaceNavbar() {
    return <nav className="workspace-navbar">
        <span className="workspace-navbar-logo">
            <img src="/matriq-logo-light.svg" alt="MatriQ Logo"/>
            <span>MatriQ</span>
        </span>

        <div className="workspace-name-group">
            <span className="workspace-label">Workspace</span>
            <span className="workspace-name-group-divider" />
            <span className="workspace-name">untitled</span>
        </div>

        {/*<div className="workspace-status">*/}
        {/*    <span className="workspace-status-icon" />*/}
        {/*    <span className="workspace-status-label">All changes saved</span>*/}
        {/*</div>*/}
    </nav>
}