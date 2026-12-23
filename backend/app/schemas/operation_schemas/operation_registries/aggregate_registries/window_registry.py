from typing import Callable

import numpy as np

from app.schemas.operation_schemas.operation_operands import (
    OperandGroupType,
    OperandGroupDefinition,
)
from app.schemas.operation_schemas.operation_definition import (
    OperationDomain,
    AggregationCategory,
    OperationDefinition,
)
from app.schemas.operation_schemas.operation_registries.aggregate_registries.helper_functions import (
    _validate_window_data,
    _validate_window_size,
)


# ============================================================
# WINDOW OPERATIONS
# ===========================================================

def _rolling_statistic(
    data: np.ndarray,
    window_size: int,
    statistic: Callable[[np.ndarray], float],
) -> np.ndarray:
    data = _validate_window_data(data)
    window_size = _validate_window_size(window_size, data.size)

    windows = np.lib.stride_tricks.sliding_window_view(
        data,
        window_size,
    )

    result = np.full(data.size, np.nan, dtype=float)

    # Require a complete window of non-missing observations.
    valid_windows = np.all(np.isfinite(windows), axis=1)

    if np.any(valid_windows):
        result[window_size - 1:] = np.where(
            valid_windows,
            np.array([
                statistic(window)
                for window in windows
            ]),
            np.nan,
        )

    return result

def rolling_sum(
    data: np.ndarray,
    window_size: int,
) -> np.ndarray:
    return _rolling_statistic(
        data,
        window_size,
        np.sum,
    )


def rolling_average(
    data: np.ndarray,
    window_size: int,
) -> np.ndarray:
    return _rolling_statistic(
        data,
        window_size,
        np.mean,
    )


def rolling_min(
    data: np.ndarray,
    window_size: int,
) -> np.ndarray:
    return _rolling_statistic(
        data,
        window_size,
        np.min,
    )


def rolling_max(
    data: np.ndarray,
    window_size: int,
) -> np.ndarray:
    return _rolling_statistic(
        data,
        window_size,
        np.max,
    )


def rolling_median(
    data: np.ndarray,
    window_size: int,
) -> np.ndarray:
    return _rolling_statistic(
        data,
        window_size,
        np.median,
    )


def rolling_variance(
    data: np.ndarray,
    window_size: int,
) -> np.ndarray:
    # Population variance (ddof=0).
    return _rolling_statistic(
        data,
        window_size,
        np.var,
    )


def rolling_standard_deviation(
    data: np.ndarray,
    window_size: int,
) -> np.ndarray:
    # Population standard deviation (ddof=0).
    return _rolling_statistic(
        data,
        window_size,
        np.std,
    )


def moving_count(
    data: np.ndarray,
    window_size: int,
) -> np.ndarray:
    data = _validate_window_data(data)
    window_size = _validate_window_size(window_size, data.size)

    windows = np.lib.stride_tricks.sliding_window_view(
        data,
        window_size,
    )

    result = np.full(data.size, np.nan, dtype=float)

    result[window_size - 1:] = np.count_nonzero(
        np.isfinite(windows),
        axis=1,
    )

    return result


def cumulative_sum(data: np.ndarray) -> np.ndarray:
    data = _validate_window_data(data)

    return np.nancumsum(data)


def cumulative_average(data: np.ndarray) -> np.ndarray:
    data = _validate_window_data(data)

    cumulative_totals = np.nancumsum(data)
    cumulative_counts = np.cumsum(np.isfinite(data))

    return np.divide(
        cumulative_totals,
        cumulative_counts,
        out=np.full(data.size, np.nan, dtype=float),
        where=cumulative_counts > 0,
    )









# ============================================================
# WINDOW OPERATION DEFINITIONS REGISTRY
# ============================================================

STATISTICAL_WINDOW_OPERATIONS: list[OperationDefinition] = [
    OperationDefinition(
        id="rolling_sum",
        name="Rolling Sum",
        description="Calculates the sum of observations within each consecutive sliding window. Results are produced only when the entire window contains valid observations.",

        domain=OperationDomain.AGGREGATION,
        category=AggregationCategory.WINDOW,
        associated_function=rolling_sum,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
            OperandGroupDefinition(
                label="Window size",
                type=OperandGroupType.SCALAR,
                value_min=1,
                value_default=3,
            ),
        ],
    ),

    OperationDefinition(
        id="rolling_average",
        name="Rolling Average",
        description="Calculates the arithmetic mean of observations within each consecutive sliding window.",

        domain=OperationDomain.AGGREGATION,
        category=AggregationCategory.WINDOW,
        associated_function=rolling_average,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
            OperandGroupDefinition(
                label="Window size",
                type=OperandGroupType.SCALAR,
                value_min=1,
                value_default=3,
            ),
        ],
    ),

    OperationDefinition(
        id="rolling_min",
        name="Rolling Minimum",
        description="Finds the smallest observation within each consecutive sliding window.",

        domain=OperationDomain.AGGREGATION,
        category=AggregationCategory.WINDOW,
        associated_function=rolling_min,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
            OperandGroupDefinition(
                label="Window size",
                type=OperandGroupType.SCALAR,
                value_min=1,
                value_default=3,
            ),
        ],
    ),

    OperationDefinition(
        id="rolling_max",
        name="Rolling Maximum",
        description="Finds the largest observation within each consecutive sliding window.",

        domain=OperationDomain.AGGREGATION,
        category=AggregationCategory.WINDOW,
        associated_function=rolling_max,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
            OperandGroupDefinition(
                label="Window size",
                type=OperandGroupType.SCALAR,
                value_min=1,
                value_default=3,
            ),
        ],
    ),

    OperationDefinition(
        id="rolling_median",
        name="Rolling Median",
        description="Calculates the median observation within each consecutive sliding window.",

        domain=OperationDomain.AGGREGATION,
        category=AggregationCategory.WINDOW,
        associated_function=rolling_median,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
            OperandGroupDefinition(
                label="Window size",
                type=OperandGroupType.SCALAR,
                value_min=1,
                value_default=3,
            ),
        ],
    ),

    OperationDefinition(
        id="rolling_variance",
        name="Rolling Variance",
        description="Calculates the population variance of observations within each consecutive sliding window.",

        domain=OperationDomain.AGGREGATION,
        category=AggregationCategory.WINDOW,
        associated_function=rolling_variance,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
            OperandGroupDefinition(
                label="Window size",
                type=OperandGroupType.SCALAR,
                value_min=1,
                value_default=3,
            ),
        ],
    ),

    OperationDefinition(
        id="rolling_standard_deviation",
        name="Rolling Standard Deviation",
        description="Calculates the population standard deviation of observations within each consecutive sliding window.",

        domain=OperationDomain.AGGREGATION,
        category=AggregationCategory.WINDOW,
        associated_function=rolling_standard_deviation,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
            OperandGroupDefinition(
                label="Window size",
                type=OperandGroupType.SCALAR,
                value_min=1,
                value_default=3,
            ),
        ],
    ),

    OperationDefinition(
        id="moving_count",
        name="Moving Count",
        description="Counts the number of non-missing observations within each consecutive sliding window.",

        domain=OperationDomain.AGGREGATION,
        category=AggregationCategory.WINDOW,
        associated_function=moving_count,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
            OperandGroupDefinition(
                label="Window size",
                type=OperandGroupType.SCALAR,
                value_min=1,
                value_default=3,
            ),
        ],
    ),

    OperationDefinition(
        id="cumulative_sum",
        name="Cumulative Sum",
        description="Calculates the running total of observations, where each result includes all preceding observations and the current observation.",

        domain=OperationDomain.AGGREGATION,
        category=AggregationCategory.WINDOW,
        associated_function=cumulative_sum,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
        ],
    ),

    OperationDefinition(
        id="cumulative_average",
        name="Cumulative Average",
        description="Calculates the running arithmetic mean of observations, where each result includes all preceding observations and the current observation.",

        domain=OperationDomain.AGGREGATION,
        category=AggregationCategory.WINDOW,
        associated_function=cumulative_average,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
        ],
    ),
]