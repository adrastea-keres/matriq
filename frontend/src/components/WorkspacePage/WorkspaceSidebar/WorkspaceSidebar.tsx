import "./WorkspaceSidebar.css";

import {useWorkspaceSidebarStore} from "../../../stores/workspaceSidebarStore.ts";

import InputSourceSection from "./InputSourceSection/InputSourceSection.tsx";
import DatasetsSection from "./DatasetsSection/DatasetsSection.tsx";
import VariablesSection from "./VariablesSection/VariablesSection.tsx";
import MatricesSection from "./MatricesSection/MatricesSection.tsx";
import VectorsSection from "./VectorsSection/VectorsSection.tsx";
import OperationsSection from "./OperationsSection/OperationsSection.tsx";


export default function WorkspaceSidebar() {
    const currentInputSource = useWorkspaceSidebarStore(
        (state) => state.currentInputSource,
    );

    return <aside className="workspace-sidebar">
        <InputSourceSection />

        {currentInputSource === 'dataset'
            ? <>
                <DatasetsSection />
                <VariablesSection />
            </>
            : <>
                <MatricesSection />
                <VectorsSection />
            </>
        }

        <OperationsSection />
    </aside>
}