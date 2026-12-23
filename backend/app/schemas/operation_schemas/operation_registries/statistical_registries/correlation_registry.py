from typing import Any

import numpy as np
from statsmodels.tsa.stattools import acf
from scipy import stats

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
    _validate_correlation_pair,
    _validate_correlation_variable,
    _validate_correlation_matrix,
)

# ============================================================
# CORRELATION OPERATIONS
# ============================================================

def calculate_pearson_correlation(
    x: np.ndarray,
    y: np.ndarray,
) -> Any:
    x, y = _validate_correlation_pair(x, y)

    return stats.pearsonr(x, y)


def calculate_spearman_correlation(
    x: np.ndarray,
    y: np.ndarray,
) -> Any:
    x, y = _validate_correlation_pair(x, y)

    # Warning is just the type-checker tripping.
    assert isinstance(x, int)
    assert isinstance(y, int)
    return stats.spearmanr(x, y)


def calculate_kendall_tau(
    x: np.ndarray,
    y: np.ndarray,
) -> Any:
    x, y = _validate_correlation_pair(x, y)

    return stats.kendalltau(x, y)


def calculate_covariance(
    x: np.ndarray,
    y: np.ndarray,
) -> float:
    x = _validate_correlation_variable(x, "First variable")
    y = _validate_correlation_variable(y, "Second variable")

    if x.size != y.size:
        raise ValueError(
            "Both variables must contain the same number of observations."
        )

    return float(np.cov(x, y, ddof=1)[0, 1])


def calculate_autocorrelation(
    variable: np.ndarray,
) -> np.ndarray:
    variable = _validate_correlation_variable(variable)

    if np.ptp(variable) == 0:
        raise ValueError(
            "Autocorrelation is undefined for a constant variable."
        )

    return acf(variable, fft=True)


def calculate_correlation_distance(
    x: np.ndarray,
    y: np.ndarray,
) -> float:
    x, y = _validate_correlation_pair(x, y)

    correlation = stats.pearsonr(x, y).statistic

    return float(1 - correlation)


def calculate_partial_correlation(
    data: np.ndarray,
) -> np.ndarray:
    import pandas as pd
    import pingouin as pg

    data = _validate_correlation_matrix(
        data,
        min_features=3,
    )

    observations, features = data.shape

    if observations <= features:
        raise ValueError(
            "Partial correlation requires more observations "
            "than variables."
        )

    centered = data - np.mean(data, axis=0)

    if np.linalg.matrix_rank(centered) < features:
        raise ValueError(
            "Partial correlation requires linearly independent variables."
        )

    result = pg.pcorr(
        pd.DataFrame(data)
    )

    return result.to_numpy()









# ============================================================
# CORRELATION OPERATION DEFINITIONS REGISTRY
# ============================================================

STATISTICS_CORRELATION_OPERATIONS: list[OperationDefinition] = [
    OperationDefinition(
        id="pearson_correlation",
        name="Pearson Correlation",
        description="Measures the strength and direction of the linear relationship between two numerical variables using the Pearson correlation coefficient, also providing a statistical significance test.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.CORRELATION,
        associated_function=calculate_pearson_correlation,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
        ],
    ),



    OperationDefinition(
        id="spearman_correlation",
        name="Spearman Correlation",
        description="Measures the strength and direction of the monotonic relationship between two numerical variables using their ranked values, also providing a statistical significance test.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.CORRELATION,
        associated_function=calculate_spearman_correlation,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
        ],
    ),



    OperationDefinition(
        id="kendall_tau",
        name="Kendall Tau",
        description="Measures ordinal association between two numerical variables by evaluating concordant and discordant observation pairs, also providing a statistical significance test.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.CORRELATION,
        associated_function=calculate_kendall_tau,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
        ],
    ),



    OperationDefinition(
        id="covariance",
        name="Covariance",
        description="Computes the sample covariance between two numerical variables, indicating whether they tend to increase or decrease together.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.CORRELATION,
        associated_function=calculate_covariance,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
        ],
    ),



    OperationDefinition(
        id="autocorrelation",
        name="Autocorrelation",
        description="Computes the autocorrelation coefficients of a numerical variable across successive lags to identify temporal or sequential dependencies.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.CORRELATION,
        associated_function=calculate_autocorrelation,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
        ],
    ),



    OperationDefinition(
        id="correlation_distance",
        name="Correlation Distance",
        description="Computes one minus the Pearson correlation coefficient between two numerical variables, producing a dissimilarity measure based on their linear relationship.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.CORRELATION,
        associated_function=calculate_correlation_distance,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
        ],
    ),



    OperationDefinition(
        id="partial_correlation",
        name="Partial Correlation",
        description="Computes the partial correlation matrix between numerical variables, measuring the relationship between each pair while statistically controlling for all remaining variables.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.CORRELATION,
        associated_function=calculate_partial_correlation,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
                operand_min=3,
                operand_max=None,
            ),
        ],
    ),
]