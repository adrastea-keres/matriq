import "./WorkspacePage.css";

import WorkspaceNavbar from "./WorkspaceNavbar/WorkspaceNavbar.tsx";
import WorkspaceSidebar from "./WorkspaceSidebar/WorkspaceSidebar.tsx";
import WorkspaceResults from "./WorkspaceResults/WorkspaceResults.tsx";

export default function WorkspacePage() {
    return <main className="workspace-page">
        <WorkspaceNavbar />

        <div className="workspace-page-content">
            <WorkspaceSidebar />
            <WorkspaceResults />
        </div>
    </main>
}