import "./SidebarListState.css";

interface ISidebarListState {
    isLoading: boolean;
    error: Error | null;
    isEmpty: boolean;
    loadingTitle: string;
    loadingDescription: string;
    emptyTitle: string;
    emptyDescription: string;
    children: React.ReactNode;
}

// Typically used by the workspace sidebar sections,
// but it's also used by the filters section in the result panel.
export default function SidebarListState({
    isLoading,
    error,
    isEmpty,

    // Used for the no-content display when it's loading (fetching data).
    loadingTitle,
    loadingDescription,

    // Used for the no-content display when, well, it's loading.
    emptyTitle,
    emptyDescription,

    children,
}: ISidebarListState) {
    if (isLoading) {
        return <div className="no-content">
            <h1>{loadingTitle}</h1>
            <p>{loadingDescription}</p>
        </div>;
    }

    if (error) {
        return <div className="no-content">
            <h1>Something went wrong :(</h1>
            <p>{error.message}</p>
        </div>;
    }

    if (isEmpty) {
        return <div className="no-content">
            <h1>{emptyTitle}</h1>
            <p>{emptyDescription}</p>
        </div>;
    }

    return children;
}