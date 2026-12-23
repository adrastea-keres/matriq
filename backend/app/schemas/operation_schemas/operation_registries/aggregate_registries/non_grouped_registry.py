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
    _validate_numerical_aggregate,
    _validate_aggregate_vector,
)


# ============================================================
# NON-GROUPED OPERATIONS
# ============================================================

def aggregate_sum(data: np.ndarray) -> int | float:
    data = _validate_numerical_aggregate(data)

    return np.sum(data).item()


def aggregate_product(data: np.ndarray) -> int | float:
    data = _validate_numerical_aggregate(data)

    return np.prod(data).item()


def aggregate_count(data: np.ndarray) -> int:
    data = _validate_aggregate_vector(data)

    return int(sum(value is not None and not (
        isinstance(value, (float, np.floating)) and np.isnan(value)
    ) for value in data))


def aggregate_count_distinct(data: np.ndarray) -> int:
    data = _validate_aggregate_vector(data)

    valid_values = [
        value for value in data
        if value is not None and not (
            isinstance(value, (float, np.floating)) and np.isnan(value)
        )
    ]

    return len(set(valid_values))


def aggregate_mean(data: np.ndarray) -> float:
    data = _validate_numerical_aggregate(data)

    return float(np.mean(data))


def aggregate_min(data: np.ndarray) -> int | float:
    data = _validate_numerical_aggregate(data)

    return np.min(data).item()


def aggregate_max(data: np.ndarray) -> int | float:
    data = _validate_numerical_aggregate(data)

    return np.max(data).item()


def aggregate_median(data: np.ndarray) -> float:
    data = _validate_numerical_aggregate(data)

    return float(np.median(data))









# ============================================================
# NON-GROUPED OPERATION DEFINITIONS REGISTRY
# ============================================================

AGGREGATION_NON_GROUPED_OPERATIONS: list[OperationDefinition] = [
    OperationDefinition(
        id="aggregate_sum",
        name="Sum",
        description="Calculates the sum of all valid numerical observations in a variable.",

        domain=OperationDomain.AGGREGATION,
        category=AggregationCategory.NON_GROUPED,
        associated_function=aggregate_sum,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
        ],
    ),

    OperationDefinition(
        id="aggregate_product",
        name="Product",
        description="Calculates the product of all valid numerical observations in a variable.",

        domain=OperationDomain.AGGREGATION,
        category=AggregationCategory.NON_GROUPED,
        associated_function=aggregate_product,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
        ],
    ),

    OperationDefinition(
        id="aggregate_count",
        name="Count",
        description="Counts the number of non-missing observations in a variable, regardless of their values or data types.",

        domain=OperationDomain.AGGREGATION,
        category=AggregationCategory.NON_GROUPED,
        associated_function=aggregate_count,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.ANY_VAR,
            ),
        ],
    ),

    OperationDefinition(
        id="aggregate_count_distinct",
        name="Count Distinct",
        description="Counts the number of distinct non-missing values in a variable.",

        domain=OperationDomain.AGGREGATION,
        category=AggregationCategory.NON_GROUPED,
        associated_function=aggregate_count_distinct,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.ANY_VAR,
            ),
        ],
    ),

    OperationDefinition(
        id="aggregate_mean",
        name="Mean",
        description="Calculates the arithmetic mean of all valid numerical observations in a variable.",

        domain=OperationDomain.AGGREGATION,
        category=AggregationCategory.NON_GROUPED,
        associated_function=aggregate_mean,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
        ],
    ),

    OperationDefinition(
        id="aggregate_min",
        name="Minimum",
        description="Returns the smallest valid numerical observation in a variable.",

        domain=OperationDomain.AGGREGATION,
        category=AggregationCategory.NON_GROUPED,
        associated_function=aggregate_min,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
        ],
    ),

    OperationDefinition(
        id="aggregate_max",
        name="Maximum",
        description="Returns the largest valid numerical observation in a variable.",

        domain=OperationDomain.AGGREGATION,
        category=AggregationCategory.NON_GROUPED,
        associated_function=aggregate_max,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
        ],
    ),

    OperationDefinition(
        id="aggregate_median",
        name="Median",
        description="Calculates the median of all valid numerical observations in a variable.",

        domain=OperationDomain.AGGREGATION,
        category=AggregationCategory.NON_GROUPED,
        associated_function=aggregate_median,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
            ),
        ],
    ),
]