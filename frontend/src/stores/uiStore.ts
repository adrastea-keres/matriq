import {create} from "zustand";

export const uiModalIds = {
    inputSource: "input-source",
    addOperation: "add-operation",
    addFilter: "add-filter",
} as const;

export const uiDropdownGroups = {
    variableTypes: "variable-types",
    matrices: "matrices",
    vectors: "vectors",
} as const;

interface UIStore {
    openModals: Record<string, boolean>;
    openDropdowns: Record<string, string | null>;
    setModalOpen: (modalId: string, isOpen: boolean) => void;
    setDropdownOpen: (groupId: string, dropdownId: string | null) => void;
    toggleDropdown: (groupId: string, dropdownId: string) => void;
}

export const useUIStore = create<UIStore>((set) => ({
    openModals: {},
    openDropdowns: {},

    setModalOpen: (modalId, isOpen) => set((state) => ({
        openModals: {
            ...state.openModals,
            [modalId]: isOpen,
        },
    })),

    setDropdownOpen: (groupId, dropdownId) => set((state) => ({
        openDropdowns: {
            ...state.openDropdowns,
            [groupId]: dropdownId,
        },
    })),

    toggleDropdown: (groupId, dropdownId) => set((state) => ({
        openDropdowns: {
            ...state.openDropdowns,
            [groupId]: state.openDropdowns[groupId] === dropdownId
                ? null
                : dropdownId,
        },
    })),
}));