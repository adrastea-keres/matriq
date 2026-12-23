import numpy as np
import pandas as pd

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
    _validate_grouped_data,
)
from app.schemas.operation_schemas.operation_registries.aggregate_registries.non_grouped_registry import (
    aggregate_sum,
    aggregate_product,
    aggregate_count,
    aggregate_count_distinct,
    aggregate_mean,
    aggregate_min,
    aggregate_max,
    aggregate_median
)


# ============================================================
# GROUPED OPERATIONS
# ============================================================

def _grouped_aggregate(
    groups: np.ndarray,
    data: np.ndarray,
    aggregation,
) -> tuple[np.ndarray, np.ndarray]:
    groups, data = _validate_grouped_data(groups, data)

    group_codes, group_labels = pd.factorize(
        groups,
        sort=False,
    )

    valid_rows = group_codes >= 0

    if not np.any(valid_rows):
        raise ValueError("No valid grouping observations were provided.")

    group_codes = group_codes[valid_rows]
    data = data[valid_rows]

    results = np.empty(
        (len(group_labels), data.shape[1]),
        dtype=object,
    )

    for group_index in range(len(group_labels)):
        group_data = data[group_codes == group_index]

        for column_index in range(data.shape[1]):
            # Recover the column's natural dtype where possible.
            column = np.asarray(
                group_data[:, column_index].tolist()
            )

            results[group_index, column_index] = aggregation(column)

    return group_labels, results

def grouped_sum(
    groups: np.ndarray,
    data: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    return _grouped_aggregate(groups, data, aggregate_sum)


def grouped_product(
    groups: np.ndarray,
    data: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    return _grouped_aggregate(groups, data, aggregate_product)


def grouped_count(
    groups: np.ndarray,
    data: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    return _grouped_aggregate(groups, data, aggregate_count)


def grouped_count_distinct(
    groups: np.ndarray,
    data: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    return _grouped_aggregate(groups, data, aggregate_count_distinct)


def grouped_mean(
    groups: np.ndarray,
    data: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    return _grouped_aggregate(groups, data, aggregate_mean)


def grouped_min(
    groups: np.ndarray,
    data: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    return _grouped_aggregate(groups, data, aggregate_min)


def grouped_max(
    groups: np.ndarray,
    data: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    return _grouped_aggregate(groups, data, aggregate_max)


def grouped_median(
    groups: np.ndarray,
    data: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    return _grouped_aggregate(groups, data, aggregate_median)









# ============================================================
# GROUPED OPERATION DEFINITIONS REGISTRY
# ============================================================


AGGREGATION_GROUPED_OPERATIONS: list[OperationDefinition] = [
    OperationDefinition(
        id="grouped_sum",
        name="Grouped Sum",
        description="Calculates the sum of numerical observations separately for each group.",

        domain=OperationDomain.AGGREGATION,
        category=AggregationCategory.GROUPED,
        associated_function=grouped_sum,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.ANY_VAR,
            ),
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
                operand_max=None,
            ),
        ],
    ),

    OperationDefinition(
        id="grouped_product",
        name="Grouped Product",
        description="Calculates the product of numerical observations separately for each group.",

        domain=OperationDomain.AGGREGATION,
        category=AggregationCategory.GROUPED,
        associated_function=grouped_product,

        operands=[
            OperandGroupDefinition(type=OperandGroupType.ANY_VAR),
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
                operand_max=None,
            ),
        ],
    ),

    OperationDefinition(
        id="grouped_count",
        name="Grouped Count",
        description="Counts the non-missing observations of each selected variable separately for every group.",

        domain=OperationDomain.AGGREGATION,
        category=AggregationCategory.GROUPED,
        associated_function=grouped_count,

        operands=[
            OperandGroupDefinition(type=OperandGroupType.ANY_VAR),
            OperandGroupDefinition(
                type=OperandGroupType.ANY_VAR,
                operand_max=None,
            ),
        ],
    ),

    OperationDefinition(
        id="grouped_count_distinct",
        name="Grouped Count Distinct",
        description="Counts the distinct non-missing values of each selected variable separately for every group.",

        domain=OperationDomain.AGGREGATION,
        category=AggregationCategory.GROUPED,
        associated_function=grouped_count_distinct,

        operands=[
            OperandGroupDefinition(type=OperandGroupType.ANY_VAR),
            OperandGroupDefinition(
                type=OperandGroupType.ANY_VAR,
                operand_max=None,
            ),
        ],
    ),

    OperationDefinition(
        id="grouped_mean",
        name="Grouped Mean",
        description="Calculates the arithmetic mean of numerical observations separately for each group.",

        domain=OperationDomain.AGGREGATION,
        category=AggregationCategory.GROUPED,
        associated_function=grouped_mean,

        operands=[
            OperandGroupDefinition(type=OperandGroupType.ANY_VAR),
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
                operand_max=None,
            ),
        ],
    ),

    OperationDefinition(
        id="grouped_min",
        name="Grouped Minimum",
        description="Returns the smallest numerical observation of each selected variable separately for every group.",

        domain=OperationDomain.AGGREGATION,
        category=AggregationCategory.GROUPED,
        associated_function=grouped_min,

        operands=[
            OperandGroupDefinition(type=OperandGroupType.ANY_VAR),
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
                operand_max=None,
            ),
        ],
    ),

    OperationDefinition(
        id="grouped_max",
        name="Grouped Maximum",
        description="Returns the largest numerical observation of each selected variable separately for every group.",

        domain=OperationDomain.AGGREGATION,
        category=AggregationCategory.GROUPED,
        associated_function=grouped_max,

        operands=[
            OperandGroupDefinition(type=OperandGroupType.ANY_VAR),
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
                operand_max=None,
            ),
        ],
    ),

    OperationDefinition(
        id="grouped_median",
        name="Grouped Median",
        description="Calculates the median of numerical observations separately for each group.",

        domain=OperationDomain.AGGREGATION,
        category=AggregationCategory.GROUPED,
        associated_function=grouped_median,

        operands=[
            OperandGroupDefinition(type=OperandGroupType.ANY_VAR),
            OperandGroupDefinition(
                type=OperandGroupType.NUMERICAL_VAR,
                operand_max=None,
            ),
        ],
    ),
]