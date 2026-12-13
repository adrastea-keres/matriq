import "./WorkspaceSidebar.css";

import {useWorkspaceSidebarStore} from "../../../stores/workspaceSidebarStore.ts";

import InputSource from "./InputSource/InputSource.tsx";
import Datasets from "./Datasets/Datasets.tsx";
import Variables from "./Variables/Variables.tsx";
import Matrices from "./Matrices/Matrices.tsx";
import Vectors from "./Vectors/Vectors.tsx";
import Operations from "./Operations/Operations.tsx";

export default function WorkspaceSidebar() {
    const currentInputSource = useWorkspaceSidebarStore(
        (state) => state.currentInputSource,
    );

    return <aside className="workspace-sidebar">
        <InputSource />

        {currentInputSource === 'dataset'
            ? <>
                <Datasets />
                <Variables />
            </>
            : <>
                <Matrices />
                <Vectors />
            </>
        }

        <Operations />
    </aside>
}