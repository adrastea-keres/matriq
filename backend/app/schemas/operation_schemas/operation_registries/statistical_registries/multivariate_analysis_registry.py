import numpy as np

from app.schemas.operation_schemas.operation_operands import (
    OperandGroupType,
    OperandGroupDefinition,
)
from app.schemas.operation_schemas.operation_definition import (
    OperationDomain,
    StatisticalCategory,
    OperationDefinition,
)
from app.schemas.operation_schemas.operation_registries.statistical_registries.helper_functions import (
    _validate_multivariate_data,
)

# ============================================================
# MULTIVARIATE ANALYSIS OPERATIONS
# ============================================================

def calculate_covariance_matrix(
    data: np.ndarray,
) -> np.ndarray:
    data = _validate_multivariate_data(
        data,
        min_features=2,
    )

    return np.cov(data, rowvar=False, ddof=1)


def calculate_correlation_matrix(
    data: np.ndarray,
) -> np.ndarray:
    data = _validate_multivariate_data(
        data,
        min_features=2,
    )

    if np.any(np.std(data, axis=0) == 0):
        raise ValueError(
            "Correlation cannot be computed for constant variables."
        )

    return np.corrcoef(data, rowvar=False)


def standardize_columns(
    data: np.ndarray,
) -> np.ndarray:
    data = _validate_multivariate_data(data)

    standard_deviations = np.std(data, axis=0)

    if np.any(standard_deviations == 0):
        raise ValueError(
            "Cannot standardize constant variables."
        )

    return (
        data - np.mean(data, axis=0)
    ) / standard_deviations


def perform_pca(
    data: np.ndarray,
    n_components: float,
) -> np.ndarray:
    from sklearn.decomposition import PCA

    data = _validate_multivariate_data(
        data,
        min_features=2,
    )

    if isinstance(n_components, (bool, np.bool_)) or not isinstance(
        n_components, (int, float, np.integer, np.floating)
    ):
        raise TypeError(
            "Number of principal components must be an integer."
        )

    if not np.isfinite(n_components):
        raise ValueError(
            "Number of principal components must be finite."
        )

    if not float(n_components).is_integer():
        raise ValueError(
            "Number of principal components must be an integer."
        )

    n_components = int(n_components)

    max_components = min(data.shape)

    if not 1 <= n_components <= max_components:
        raise ValueError(
            f"Number of principal components must be between "
            f"1 and {max_components}."
        )

    return PCA(
        n_components=n_components,
    ).fit_transform(data)





# ============================================================
# MULTIVARIATE ANALYSIS OPERATION DEFINITIONS REGISTRY
# ============================================================

STATISTICS_MULTIVARIATE_ANALYSIS_OPERATIONS: list[OperationDefinition] = [
    OperationDefinition(
        id="covariance_matrix",
        name="Covariance Matrix",
        description="Computes the sample covariance between every pair of numerical variables, producing a symmetric matrix that describes how variables vary together.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.MULTIVARIATE_ANALYSIS,
        associated_function=calculate_covariance_matrix,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
                operand_min=2,
                operand_max=None,
            ),
        ],
    ),



    OperationDefinition(
        id="correlation_matrix",
        name="Correlation Matrix",
        description="Computes the pairwise Pearson correlation coefficients between numerical variables, producing a symmetric matrix that describes the strength and direction of their linear relationships.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.MULTIVARIATE_ANALYSIS,
        associated_function=calculate_correlation_matrix,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
                operand_min=2,
                operand_max=None,
            ),
        ],
    ),



    OperationDefinition(
        id="standardize_columns",
        name="Standardize Columns",
        description="Standardizes each numerical variable independently by subtracting its mean and dividing by its population standard deviation, producing variables with a mean of zero and a standard deviation of one.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.MULTIVARIATE_ANALYSIS,
        associated_function=standardize_columns,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
                operand_min=1,
                operand_max=None,
            ),
        ],
    ),



    OperationDefinition(
        id="principal_component_analysis",
        name="Principal Component Analysis",
        description="Performs Principal Component Analysis (PCA) to transform numerical variables into a specified number of uncorrelated principal components, ordered by the amount of variance they explain.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.MULTIVARIATE_ANALYSIS,
        associated_function=perform_pca,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
                operand_min=2,
                operand_max=None,
            ),
            OperandGroupDefinition(
                label="Number of principal components",
                type=OperandGroupType.SCALAR,
                value_min=1,
            ),
        ],
    ),
]