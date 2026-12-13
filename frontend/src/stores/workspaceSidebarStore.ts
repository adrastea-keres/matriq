import { create } from 'zustand';

export type InputSourceType = 'dataset' | 'matrix-vector';
export type MatrixVectorType = 'matrix' | 'vector';
export type OperationDomainType = 'statistics' | 'linear_algebra' | 'aggregation';
export type OperationCategoryType =
    'descriptive' | 'inferential' | 'multivariate_analysis' | 'correlation' | 'regression_modeling'
    | 'vector' | 'matrix' | 'linear_system' | 'decomposition' | 'transformation'
    | 'non_grouped' | 'grouped' | 'window';

interface WorkspaceSidebarStore {
    currentInputSource: InputSourceType;
    setCurrentInputSource: (source: InputSourceType) => void;

    currentMatrixVector: MatrixVectorType;
    setCurrentMatrixVector: (matrix: MatrixVectorType) => void;

    currentOperationDomain: OperationDomainType;
    setCurrentOperationDomain: (operationDomain: OperationDomainType) => void;

    currentOperationCategory: OperationCategoryType;
    setCurrentOperationCategory: (operationCategory: OperationCategoryType) => void;

    currentOperationDefinition: string | null;
    setCurrentOperationDefinition: (operationDefinition: string | null) => void;
}

export const useWorkspaceSidebarStore
    = create<WorkspaceSidebarStore>((set) => ({
    currentInputSource: 'dataset',
    setCurrentInputSource: (source: InputSourceType) =>
        set({ currentInputSource: source }),

    currentMatrixVector: 'matrix',
    setCurrentMatrixVector: (matrix: MatrixVectorType) =>
        set({ currentMatrixVector: matrix }),

    currentOperationDomain: 'statistics',
    setCurrentOperationDomain: (domain: OperationDomainType) =>
        set({ currentOperationDomain: domain }),

    currentOperationCategory: 'descriptive',
    setCurrentOperationCategory: (category: OperationCategoryType) =>
        set({ currentOperationCategory: category }),

    currentOperationDefinition: null,
    setCurrentOperationDefinition: (definition: string | null) =>
        set({ currentOperationDefinition: definition }),
}));