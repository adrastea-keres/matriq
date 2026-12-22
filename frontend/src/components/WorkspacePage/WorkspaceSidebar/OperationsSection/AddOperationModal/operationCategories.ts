import type {
    OperationCategoryType,
    OperationDomainType,
} from "../../../../../stores/workspaceSidebarStore.ts";

export const operationCategories: Record<OperationDomainType, OperationCategoryType[]> = {
    statistics: [
        "descriptive",
        "inferential",
        "multivariate_analysis",
        "correlation",
        "regression_modeling",
    ],
    linear_algebra: [
        "vector",
        "matrix",
        "linear_system",
        "decomposition",
        "transformation",
    ],
    aggregation: [
        "non_grouped",
        "grouped",
        "window",
    ],
};