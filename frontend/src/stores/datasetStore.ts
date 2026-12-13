import { create } from 'zustand';

interface DatasetStore {
    activeDatasetId: string | null;
    setActiveDatasetId: (id: string | null) => void;
}

export const useDatasetStore
    = create<DatasetStore>((set) => ({
    activeDatasetId: null,
    setActiveDatasetId: (id: string | null) =>
        set({ activeDatasetId: id }),
}));