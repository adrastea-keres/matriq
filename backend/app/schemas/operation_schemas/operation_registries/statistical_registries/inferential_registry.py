import numpy as np
from scipy import stats
from typing import Any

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
    _validate_confidence_level,
    _validate_sample_size,
    _validate_real_statistical_scalar,
    _validate_variable,
    _validate_degrees_of_freedom,
    _validate_nonnegative_integer,
    _extract_scipy_scalar,
)

# ============================================================
# INFERENTIAL STATISTICS OPERATIONS
# ============================================================

def calculate_standard_error(
    variable: np.ndarray,
) -> float:
    variable = _validate_numerical_variable(variable)

    if variable.size < 2:
        raise ValueError(
            "At least two observations are required to calculate "
            "the standard error."
        )

    return _extract_scipy_scalar(stats.sem(variable))


def calculate_confidence_interval(
    variable: np.ndarray,
    confidence: float,
) -> tuple[float, float]:
    variable = _validate_numerical_variable(variable)
    confidence = _validate_confidence_level(confidence)

    if variable.size < 2:
        raise ValueError(
            "At least two observations are required to calculate "
            "a confidence interval."
        )

    interval = stats.t.interval(
        confidence,
        df=variable.size - 1,
        loc=np.mean(variable),
        scale=stats.sem(variable),
    )

    return (
        _extract_scipy_scalar(interval[0]),
        _extract_scipy_scalar(interval[1]),
    )


def calculate_proportion_confidence_interval(
    sample_size: float,
    successes: float,
    confidence: float,
) -> tuple[float, float]:
    from statsmodels.stats.proportion import proportion_confint

    sample_size = _validate_sample_size(sample_size)
    successes = _validate_nonnegative_integer(
        successes,
        "Number of successes",
    )
    confidence = _validate_confidence_level(confidence)

    if successes > sample_size:
        raise ValueError(
            "Number of successes cannot exceed the sample size."
        )

    alpha = 1 - confidence

    lower, upper = proportion_confint(
        count=successes,
        nobs=sample_size,
        alpha=alpha,
        method="wilson",
    )

    return float(lower), float(upper)


def perform_one_sample_t_test(
    variable: np.ndarray,
    population_mean: float,
) -> Any:
    variable = _validate_numerical_variable(variable)
    population_mean = _validate_real_statistical_scalar(
        population_mean,
        "Hypothesized population mean",
    )

    if variable.size < 2:
        raise ValueError(
            "At least two observations are required to perform "
            "a one-sample t-test."
        )

    return stats.ttest_1samp(
        variable,
        popmean=population_mean,
        alternative="two-sided",
    )

    """
    result = stats.ttest_1samp(data, popmean=50)

    statistic = result.statistic
    p_value = result.pvalue
    degrees_of_freedom = result.df
    """


def perform_two_sample_t_test(
    first_variable: np.ndarray,
    second_variable: np.ndarray,
) -> Any:
    first_variable = _validate_numerical_variable(
        first_variable,
        "First variable",
    )
    second_variable = _validate_numerical_variable(
        second_variable,
        "Second variable",
    )

    if first_variable.size < 2 or second_variable.size < 2:
        raise ValueError(
            "Both samples must contain at least two observations."
        )

    return stats.ttest_ind(
        first_variable,
        second_variable,
        equal_var=False,
        alternative="two-sided",
    )

    """
    statistic = result.statistic
    p_value = result.pvalue
    degrees_of_freedom = result.df
    """


def perform_chi_square_goodness_of_fit(
    observed_frequencies: np.ndarray,
    expected_frequencies: np.ndarray,
) -> Any:
    observed_frequencies = np.asarray(observed_frequencies)
    expected_frequencies = np.asarray(expected_frequencies)

    for frequencies, name in (
        (observed_frequencies, "Observed frequencies"),
        (expected_frequencies, "Expected frequencies"),
    ):
        if frequencies.ndim != 1:
            raise ValueError(
                f"{name} must be a one-dimensional array."
            )

        if frequencies.size < 2:
            raise ValueError(
                f"{name} must contain at least two categories."
            )

        if not np.issubdtype(frequencies.dtype, np.number):
            raise TypeError(
                f"{name} must contain numerical values."
            )

        if (
            np.issubdtype(frequencies.dtype, np.complexfloating)
            or not np.all(np.isfinite(frequencies))
        ):
            raise ValueError(
                f"{name} must contain finite real values."
            )

        if np.any(frequencies < 0):
            raise ValueError(
                f"{name} cannot contain negative values."
            )

    if observed_frequencies.shape != expected_frequencies.shape:
        raise ValueError(
            "Observed and expected frequencies must have "
            "the same number of categories."
        )

    if np.sum(observed_frequencies) <= 0:
        raise ValueError(
            "Observed frequencies must have a positive total."
        )

    if np.any(expected_frequencies <= 0):
        raise ValueError(
            "Expected frequencies must be strictly positive."
        )

    if not np.isclose(
        np.sum(observed_frequencies),
        np.sum(expected_frequencies),
    ):
        raise ValueError(
            "Observed and expected frequencies must have "
            "the same total."
        )

    return stats.chisquare(
        f_obs=observed_frequencies,
        f_exp=expected_frequencies,
    )

    """
    statistic = result.statistic
    p_value = result.pvalue
    """


def perform_categorical_goodness_of_fit(
    variable: np.ndarray,
) -> Any:
    variable = _validate_variable(variable)

    categories, observed_frequencies = np.unique(
        variable,
        return_counts=True,
    )

    if categories.size < 2:
        raise ValueError(
            "At least two distinct categories are required "
            "for a goodness-of-fit test."
        )

    expected_frequencies = np.full(
        categories.size,
        variable.size / categories.size,
        dtype=float,
    )

    return perform_chi_square_goodness_of_fit(
        observed_frequencies,
        expected_frequencies,
    )

    """
    statistic = result.statistic
    p_value = result.pvalue
    """


def perform_chi_square_independence(
    first_variable: np.ndarray,
    second_variable: np.ndarray,
) -> Any:
    first_variable = _validate_variable(
        first_variable,
        "First categorical variable",
    )
    second_variable = _validate_variable(
        second_variable,
        "Second categorical variable",
    )

    if first_variable.size != second_variable.size:
        raise ValueError(
            "Both categorical variables must contain the same "
            "number of observations."
        )

    contingency_table = stats.contingency.crosstab(
        first_variable,
        second_variable,
    ).count

    if contingency_table.shape[0] < 2 or contingency_table.shape[1] < 2:
        raise ValueError(
            "Both variables must contain at least two distinct "
            "categories."
        )

    return stats.chi2_contingency(
        contingency_table,
        correction=True,
    )

    """
    statistic = result.statistic
    p_value = result.pvalue
    degrees_of_freedom = result.dof
    expected_frequencies = result.expected_freq
    """


def calculate_t_test_p_value(
    t_statistic: float,
    degrees_of_freedom: float,
) -> float:
    t_statistic = _validate_real_statistical_scalar(
        t_statistic,
        "T statistic",
    )
    degrees_of_freedom = _validate_degrees_of_freedom(
        degrees_of_freedom,
    )

    return _extract_scipy_scalar(
        2 * stats.t.sf(
            abs(t_statistic),
            df=degrees_of_freedom,
        )
    )







# ============================================================
# INFERENTIAL STATISTICS OPERATION DEFINITIONS REGISTRY
# ============================================================

STATISTICS_INFERENTIAL_OPERATIONS: list[OperationDefinition] = [
    OperationDefinition(
        id="standard_error",
        name="Standard Error",
        description="Calculates the standard error of the sample mean, measuring the estimated variability of the sample mean across repeated samples from the same population.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.INFERENTIAL,
        associated_function=calculate_standard_error,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
        ],
    ),



    OperationDefinition(
        id="confidence_interval",
        name="Confidence Interval",
        description="Calculates a two-sided confidence interval for a population mean using the Student's t-distribution and the sample standard error.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.INFERENTIAL,
        associated_function=calculate_confidence_interval,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
            OperandGroupDefinition(
                label="Confidence Level",
                type=OperandGroupType.SCALAR,
                value_min=0,
                value_max=1,
                value_exclusive=True,
                value_default=0.95,
            ),
        ],
    ),



    OperationDefinition(
        id="proportion_confidence_interval",
        name="Confidence Interval for a Proportion",
        description="Calculates a Wilson score confidence interval for a population proportion using the observed number of successes and the total sample size.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.INFERENTIAL,
        associated_function=calculate_proportion_confidence_interval,

        operands=[
            OperandGroupDefinition(
                label="Sample Size",
                type=OperandGroupType.SCALAR,
                value_min=1,
            ),
            OperandGroupDefinition(
                label="Number of Successes",
                type=OperandGroupType.SCALAR,
                value_min=0,
            ),
            OperandGroupDefinition(
                label="Confidence Level",
                type=OperandGroupType.SCALAR,
                value_min=0,
                value_max=1,
                value_exclusive=True,
                value_default=0.95,
            ),
        ],
    ),



    OperationDefinition(
        id="one_sample_t_test",
        name="One-Sample T-Test",
        description="Performs a two-sided one-sample Student's t-test to determine whether the population mean differs significantly from a specified hypothesized mean.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.INFERENTIAL,
        associated_function=perform_one_sample_t_test,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
            OperandGroupDefinition(
                label="Hypothesized Population Mean",
                type=OperandGroupType.SCALAR,
            ),
        ],
    ),



    OperationDefinition(
        id="two_sample_t_test",
        name="Two-Sample T-Test",
        description="Performs a two-sided Welch's independent two-sample t-test to determine whether the means of two independent populations differ significantly without assuming equal population variances.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.INFERENTIAL,
        associated_function=perform_two_sample_t_test,

        operands=[
            OperandGroupDefinition(
                label="First Sample",
                type=OperandGroupType.NUMERICAL_VAR,
            ),
            OperandGroupDefinition(
                label="Second Sample",
                type=OperandGroupType.NUMERICAL_VAR,
            ),
        ],
    ),



    OperationDefinition(
        id="chi_square_goodness_of_fit",
        name="Chi-Square Goodness-of-Fit Test",
        description="Performs a chi-square goodness-of-fit test to determine whether observed category frequencies differ significantly from specified expected frequencies.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.INFERENTIAL,
        associated_function=perform_chi_square_goodness_of_fit,

        operands=[
            OperandGroupDefinition(
                label="Observed Frequencies",
                type=OperandGroupType.NUMERICAL_VAR,
            ),
            OperandGroupDefinition(
                label="Expected Frequencies",
                type=OperandGroupType.NUMERICAL_VAR,
            ),
        ],
    ),



    OperationDefinition(
        id="chi_square_goodness_of_fit_categorical",
        name="Chi-Square Goodness-of-Fit Test (Categorical)",
        description="Performs a chi-square goodness-of-fit test directly on categorical observations, testing whether the observed categories follow a uniform distribution in which all categories are equally probable.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.INFERENTIAL,
        associated_function=perform_categorical_goodness_of_fit,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.CATEGORICAL_VAR,
            ),
        ],
    ),



    OperationDefinition(
        id="chi_square_independence",
        name="Chi-Square Test of Independence",
        description="Performs a chi-square test of independence on two categorical variables to determine whether an association exists between their categories.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.INFERENTIAL,
        associated_function=perform_chi_square_independence,

        operands=[
            OperandGroupDefinition(
                label="First Categorical Variable",
                type=OperandGroupType.CATEGORICAL_VAR,
            ),
            OperandGroupDefinition(
                label="Second Categorical Variable",
                type=OperandGroupType.CATEGORICAL_VAR,
            ),
        ],
    ),



    OperationDefinition(
        id="p_value",
        name="Two-Sided T-Test P-Value",
        description="Calculates the two-sided p-value of an observed Student's t-statistic using its corresponding degrees of freedom, quantifying how extreme the observed statistic is under the null hypothesis.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.INFERENTIAL,
        associated_function=calculate_t_test_p_value,

        operands=[
            OperandGroupDefinition(
                label="T Statistic",
                type=OperandGroupType.SCALAR,
            ),
            OperandGroupDefinition(
                label="Degrees of Freedom",
                type=OperandGroupType.SCALAR,
                value_min=0,
                value_exclusive=True,
            ),
        ],
    ),
]