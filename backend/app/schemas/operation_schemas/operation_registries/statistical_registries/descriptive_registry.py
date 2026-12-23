import numpy as np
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
    _validate_numerical_variable,
    _validate_variable,
    _validate_real_statistical_scalar,
    _extract_scipy_scalar,
)

# ============================================================
# DESCRIPTIVE STATISTICS OPERATIONS
# ============================================================

def calculate_mean(variable: np.ndarray) -> float:
    variable = _validate_numerical_variable(variable)

    return np.mean(variable)


def calculate_median(variable: np.ndarray) -> float:
    variable = _validate_numerical_variable(variable)

    return np.median(variable)


def calculate_mode(variable: np.ndarray):
    variable = _validate_numerical_variable(variable)

    result = stats.mode(variable, keepdims=False)

    return result.mode


def calculate_maximum(variable: np.ndarray):
    variable = _validate_numerical_variable(variable)

    return np.max(variable)


def calculate_minimum(variable: np.ndarray):
    variable = _validate_numerical_variable(variable)

    return np.min(variable)


def calculate_range(variable: np.ndarray):
    variable = _validate_numerical_variable(variable)

    return np.ptp(variable)


def calculate_variance(variable: np.ndarray) -> float:
    variable = _validate_numerical_variable(variable)

    return np.var(variable, ddof=0)


def calculate_standard_deviation(variable: np.ndarray) -> float:
    variable = _validate_numerical_variable(variable)

    return np.std(variable, ddof=0)


def calculate_quantile(
    variable: np.ndarray,
    percentile: float,
) -> float:
    variable = _validate_numerical_variable(variable)
    percentile = _validate_real_statistical_scalar(
        percentile,
        "Percentile",
    )

    if not 0 <= percentile <= 100:
        raise ValueError("Percentile must be between 0 and 100.")

    return np.quantile(variable, percentile / 100)


def calculate_interquartile_range(variable: np.ndarray) -> float:
    variable = _validate_numerical_variable(variable)

    result = stats.iqr(variable)

    return _extract_scipy_scalar(result)


def calculate_skewness(variable: np.ndarray) -> float:
    variable = _validate_numerical_variable(variable)

    if variable.size < 3:
        raise ValueError(
            "At least three observations are required to calculate skewness."
        )

    if np.all(variable == variable[0]):
        raise ValueError(
            "Skewness is undefined for a constant variable."
        )

    result = stats.skew(variable, bias=True)

    return _extract_scipy_scalar(result)


def calculate_kurtosis(variable: np.ndarray) -> float:
    variable = _validate_numerical_variable(variable)

    if variable.size < 4:
        raise ValueError(
            "At least four observations are required to calculate kurtosis."
        )

    if np.all(variable == variable[0]):
        raise ValueError(
            "Kurtosis is undefined for a constant variable."
        )

    result = stats.kurtosis(
        variable,
        fisher=True,
        bias=True,
    )

    return _extract_scipy_scalar(result)


def calculate_frequency(
    variable: np.ndarray,
    value: float,
) -> int:
    variable = _validate_numerical_variable(variable)
    value = _validate_real_statistical_scalar(value, "Target value")

    return int(np.count_nonzero(variable == value))


def calculate_frequency_distribution(
    variable: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    variable = _validate_variable(variable)

    try:
        values, counts = np.unique(
            variable,
            return_counts=True,
        )
    except TypeError as exc:
        raise ValueError(
            "Variable values must be mutually comparable to calculate "
            "a frequency distribution."
        ) from exc

    return values, counts









# ============================================================
# DESCRIPTIVE OPERATION DEFINITIONS REGISTRY
# ============================================================

STATISTICS_DESCRIPTIVE_OPERATIONS: list[OperationDefinition] = [
    OperationDefinition(
        id="mean",
        name="Mean",
        description="Calculates the arithmetic mean of a numerical variable by dividing the sum of its observations by the number of non-missing observations.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.DESCRIPTIVE,
        associated_function=calculate_mean,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
        ],
    ),



    OperationDefinition(
        id="median",
        name="Median",
        description="Calculates the median of a numerical variable, representing the middle value when its observations are arranged in ascending order.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.DESCRIPTIVE,
        associated_function=calculate_median,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
        ],
    ),



    OperationDefinition(
        id="mode",
        name="Mode",
        description="Identifies the most frequently occurring numerical value in a variable. When multiple values share the highest frequency, the smallest mode is returned.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.DESCRIPTIVE,
        associated_function=calculate_mode,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
        ],
    ),



    OperationDefinition(
        id="max",
        name="Maximum",
        description="Identifies the largest observed numerical value in a variable.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.DESCRIPTIVE,
        associated_function=calculate_maximum,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
        ],
    ),



    OperationDefinition(
        id="min",
        name="Minimum",
        description="Identifies the smallest observed numerical value in a variable.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.DESCRIPTIVE,
        associated_function=calculate_minimum,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
        ],
    ),



    OperationDefinition(
        id="range",
        name="Range",
        description="Measures the total spread of a numerical variable by calculating the difference between its maximum and minimum observed values.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.DESCRIPTIVE,
        associated_function=calculate_range,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
        ],
    ),



    OperationDefinition(
        id="variance",
        name="Variance",
        description="Measures the average squared deviation of observations from their arithmetic mean, quantifying the dispersion of a numerical variable.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.DESCRIPTIVE,
        associated_function=calculate_variance,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
        ],
    ),



    OperationDefinition(
        id="standard_deviation",
        name="Standard Deviation",
        description="Measures the dispersion of observations around their arithmetic mean by calculating the square root of their variance, expressed in the original unit of measurement.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.DESCRIPTIVE,
        associated_function=calculate_standard_deviation,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
        ],
    ),



    OperationDefinition(
        id="quantile",
        name="Quantile",
        description="Calculates the value below which a specified percentage of observations in a numerical variable falls, using linear interpolation when necessary.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.DESCRIPTIVE,
        associated_function=calculate_quantile,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
            OperandGroupDefinition(
                type=OperandGroupType.SCALAR,
                label="Percentile",
                value_min=0,
                value_max=100,
                value_default=50,
            ),
        ],
    ),



    OperationDefinition(
        id="interquartile_range",
        name="Interquartile Range",
        description="Measures the spread of the middle 50% of observations by calculating the difference between the third and first quartiles.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.DESCRIPTIVE,
        associated_function=calculate_interquartile_range,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
        ],
    ),



    OperationDefinition(
        id="skewness",
        name="Skewness",
        description="Measures the asymmetry of a numerical variable's distribution around its mean, indicating whether its observations are more heavily concentrated toward one side of the distribution.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.DESCRIPTIVE,
        associated_function=calculate_skewness,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
        ],
    ),



    OperationDefinition(
        id="kurtosis",
        name="Kurtosis",
        description="Measures the standardized fourth central moment of a numerical distribution, with excess kurtosis expressing the result relative to the normal distribution.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.DESCRIPTIVE,
        associated_function=calculate_kurtosis,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
        ],
    ),



    OperationDefinition(
        id="frequency",
        name="Frequency",
        description="Counts the number of occurrences of a specified numerical value within a numerical variable.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.DESCRIPTIVE,
        associated_function=calculate_frequency,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
                label="Variable",
            ),
            OperandGroupDefinition(
                type=OperandGroupType.SCALAR,
                label="Value to Count",
            ),
        ],
    ),



    OperationDefinition(
        id="frequency_distribution",
        name="Frequency Distribution",
        description="Produces a frequency distribution by identifying each distinct observed value or category in a variable and counting its occurrences.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.DESCRIPTIVE,
        associated_function=calculate_frequency_distribution,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.ANY_VAR,
            ),
        ],
    ),
]