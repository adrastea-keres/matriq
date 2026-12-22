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
            // [groupId] is a computed property name, so if
            // groupId === "navigation", then it becomes
            // "navigation: ...", or something like that.

            // If the currently open dropdown matches the
            // clicked dropdown, then set it to null (close it).
            // Otherwise, set it to dropdownId (open it).
            [groupId]: state.openDropdowns[groupId] === dropdownId
                ? null
                : dropdownId,
        },
    })),
}));