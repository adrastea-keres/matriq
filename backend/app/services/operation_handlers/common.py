import math
from typing import Any
from uuid import UUID

import numpy as np

from app.schemas.dataset_schemas import DatasetData
from app.schemas.operation_schemas.operation_definition import (
    OperationDefinition,
    OperationRequest,
    OperationRequestOperand,
    OperationResult,
    OperationResultItem,
    OperationResultMetadata,
    OperationResultTypeName,
    RecommendedVisual,
    Table,
)
from app.schemas.operation_schemas.operation_operands import OperandType


_REQUEST_TYPE_BY_OPERAND_TYPE = {
    OperandType.ANY_VAR: "variable",
    OperandType.IDENTIFIER_VAR: "variable",
    OperandType.NUMERICAL_VAR: "variable",
    OperandType.CATEGORICAL_VAR: "variable",
    OperandType.MATRIX: "matrix",
    OperandType.VECTOR: "vector",
    OperandType.SCALAR: "scalar",
}

_DECOMPOSITION_LABELS = {
    "lu_decomposition": (
        "Permutation Matrix",
        "Lower Triangular Matrix",
        "Upper Triangular Matrix",
    ),
    "qr_decomposition": ("Q Matrix", "R Matrix"),
    "svd": ("U Matrix", "Singular Values", "Vh Matrix"),
    "eigen_decomposition": ("Eigenvectors", "Eigenvalue Matrix"),
    "polar_decomposition": ("Unitary Factor", "Positive Semidefinite Factor"),
    "schur_decomposition": ("Schur Vectors", "Schur Form"),
}




def dispatch_registered_operation(
    request: OperationRequest,
    resolved_operands: list[Any],
    definitions: list[OperationDefinition],
) -> OperationResult:
    # Look up the selected registry entry; its domain and category were selected earlier.
    definition = next(
        (
            operation
            for operation in definitions
            if operation.id == request.operation_id
        ),
        None,
    )

    if definition is None:
        raise LookupError(
            f"Unknown operation '{request.operation_id}' for "
            f"{request.domain}/{request.category}."
        )

    # Adapt frontend operands to the function signature declared by the registry.
    operands = _prepare_operands(definition, request, resolved_operands)
    # Run the registered function, then convert its return value into API result items.
    value = definition.associated_function(*operands)
    result_items = _result_items(definition, value)

    return OperationResult(
        name=request.name or definition.name,
        description=request.description or definition.description,
        result_items=result_items,
        metadata=OperationResultMetadata(),
    )







def _prepare_operands(
    definition: OperationDefinition,
    request: OperationRequest,
    resolved_operands: list[Any],
) -> list[Any]:
    # The request and resolved values must stay aligned in their original order.
    if len(request.operands) != len(resolved_operands):
        raise ValueError("Resolved operand count does not match the request.")

    prepared: list[Any] = []
    request_index = 0

    for spec_index, spec in enumerate(definition.operands):
        # Reserve enough remaining inputs for every later operand's minimum count.
        minimum_after = sum(
            later_spec.operand_min
            for later_spec in definition.operands[spec_index + 1:]
        )
        available = len(request.operands) - request_index
        count = available - minimum_after

        if spec.operand_max is not None:
            count = min(count, spec.operand_max)

        if count < spec.operand_min:
            raise ValueError(
                f"Operation '{definition.id}' requires at least "
                f"{spec.operand_min} operand(s) for '{spec.label}'."
            )

        if spec.operand_max is not None and count > spec.operand_max:
            raise ValueError(
                f"Operation '{definition.id}' accepts at most "
                f"{spec.operand_max} operand(s) for '{spec.label}'."
            )

        end_index = request_index + count
        supplied = request.operands[request_index:end_index]
        values = resolved_operands[request_index:end_index]
        expected_type = _REQUEST_TYPE_BY_OPERAND_TYPE[spec.type]

        # Registry declarations describe what the UI should send; enforce it here too.
        for operand in supplied:
            if operand.type != expected_type:
                raise ValueError(
                    f"Operand '{spec.label}' must be of type "
                    f"'{expected_type}'."
                )

        if spec.operand_max is None and expected_type == "variable":
            if spec.type == OperandType.NUMERICAL_VAR:
                # Numerical repeatable operands are passed as columns of one matrix.
                prepared.append(
                    _combine_variable_arrays(
                        resolved_operands,
                        request_index,
                        end_index,
                    )
                )
            else:
                # Categorical/identifier repeats are combined without numeric checks.
                prepared.append(
                    _combine_variable_columns(
                        values,
                        request_index,
                    )
                )
        else:
            prepared.extend(values)

        request_index = end_index

    if request_index != len(request.operands):
        raise ValueError(
            f"Operation '{definition.id}' received too many operands."
        )

    return prepared





def _combine_variable_columns(
    values: list[Any],
    start_index: int,
) -> np.ndarray:
    # Repeated variables become columns so operations can work row-by-row.
    arrays = []

    for offset, value in enumerate(values):
        array = np.asarray(value)
        # Each selected variable represents one observation column, not a matrix.
        if array.ndim != 1:
            raise ValueError(
                f"Operand at index {start_index + offset} must be "
                "a one-dimensional array."
            )
        arrays.append(array)

    if not arrays:
        raise ValueError("At least one variable is required.")

    if len({array.size for array in arrays}) != 1:
        raise ValueError(
            "All variables must have the same number of observations."
        )

    # A shared observation count is required before columns can be stacked.
    return np.column_stack(arrays)





def _result_items(
    definition: OperationDefinition,
    value: Any,
) -> list[OperationResultItem]:
    # Some scientific functions return structured objects or tuples, not one value.
    operation_id = definition.id

    if hasattr(value, "statistic") and hasattr(value, "pvalue"):
        # Convert common statistical-test objects into separate labeled results.
        items = [
            _make_result_item("Test statistic", value.statistic, definition),
            _make_result_item("P-value", value.pvalue, definition),
        ]

        degrees_of_freedom = getattr(value, "df", getattr(value, "dof", None))
        if degrees_of_freedom is not None:
            items.append(
                _make_result_item("Degrees of freedom", degrees_of_freedom, definition)
            )

        expected_frequencies = getattr(value, "expected_freq", None)
        if expected_frequencies is not None:
            items.append(
                _make_result_item(
                    "Expected frequencies",
                    expected_frequencies,
                    definition,
                )
            )

        return items

    if operation_id == "frequency_distribution":
        # Keep categories and their counts together as a chartable two-column table.
        categories, frequencies = value
        table = Table(
            columns=["Value", "Frequency"],
            rows=[
                [_table_cell(category), _table_cell(frequency)]
                for category, frequency in zip(categories, frequencies)
            ],
        )
        return [_make_result_item("Frequency Distribution", table, definition)]

    if operation_id.startswith("grouped_"):
        # Grouped operations return group labels alongside one or more result columns.
        groups, values = value
        values = np.asarray(values, dtype=object)
        if values.ndim == 1:
            values = values.reshape(-1, 1)

        columns = ["Group"] + [
            f"Value {index + 1}" for index in range(values.shape[1])
        ]
        rows = [
            [_table_cell(group)]
            + [_table_cell(cell) for cell in row]
            for group, row in zip(groups, values)
        ]
        return [_make_result_item("Grouped Results", Table(columns=columns, rows=rows), definition)]

    if isinstance(value, tuple):
        # Explain interval tuples as one result; other tuples represent distinct outputs.
        if operation_id in {"confidence_interval", "proportion_confidence_interval"}:
            return [_make_result_item("Confidence Interval", list(value), definition)]

        labels = _DECOMPOSITION_LABELS.get(operation_id)
        if labels is None:
            labels = tuple(
                f"Result {index + 1}" for index in range(len(value))
            )

        return [
            _make_result_item(
                labels[index] if index < len(labels) else f"Result {index + 1}",
                item,
                definition,
            )
            for index, item in enumerate(value)
        ]

    if operation_id == "system_solution_count":
        # Replace numeric sentinel values with text that is meaningful to users.
        if np.isinf(value):
            value = "Infinitely many solutions"
        elif value == 0:
            value = "No solutions"
        elif value == 1:
            value = "One solution"

    if isinstance(value, (bool, np.bool_)):
        value = "Yes" if value else "No"

    return [_make_result_item(definition.name, value, definition)]






def _make_result_item(
    label: str,
    value: Any,
    definition: OperationDefinition,
) -> OperationResultItem:
    # Normalize the value first so the API type matches the JSON-ready representation.
    result_type, normalized_value = _normalize_value(value)
    return OperationResultItem(
        type=result_type,
        label=label,
        interpretation=definition.description,
        value=normalized_value,
        recommended_visual=_recommended_visual(definition.id, result_type),
    )






def _normalize_value(value: Any) -> tuple[OperationResultTypeName, Any]:
    # Handle project tables and arrays before the general Python scalar cases.
    if isinstance(value, Table):
        return OperationResultTypeName.TABLE, value

    if isinstance(value, np.ndarray):
        return _normalize_array(value)

    if isinstance(value, np.generic):
        value = value.item()

    if isinstance(value, bool):
        # Booleans are shown as readable text by the current result schema.
        return OperationResultTypeName.TEXT, "Yes" if value else "No"

    if isinstance(value, complex):
        # A real-valued complex number can still be displayed as an ordinary scalar.
        if value.imag == 0:
            return _normalize_value(value.real)
        return OperationResultTypeName.TEXT, _format_complex(value)

    if isinstance(value, (int, float)):
        # JSON does not support NaN or infinity, so turn those into explicit text.
        if isinstance(value, float) and not math.isfinite(value):
            return OperationResultTypeName.TEXT, _format_non_finite(value)
        if isinstance(value, int):
            return OperationResultTypeName.SCALAR, value
        return OperationResultTypeName.SCALAR, float(value)

    if isinstance(value, str):
        return OperationResultTypeName.TEXT, value

    if isinstance(value, (list, tuple)):
        # Treat ordinary sequences using the same shape/type rules as NumPy arrays.
        return _normalize_array(np.asarray(value))

    raise TypeError(f"Unsupported operation result value: {type(value).__name__}.")






def _normalize_array(
    value: np.ndarray,
) -> tuple[OperationResultTypeName, Any]:
    # Result dimensions determine whether the frontend receives a number, vector, matrix, or table.
    array = np.asarray(value)

    if array.ndim == 0:
        # A zero-dimensional array is just a wrapped scalar.
        return _normalize_value(array.item())

    if np.issubdtype(array.dtype, np.complexfloating):
        # Preserve non-real complex components as separate table columns.
        if np.all(array.imag == 0):
            array = array.real
        else:
            return _complex_array_table(array)

    if array.ndim == 1:
        if np.issubdtype(array.dtype, np.number):
            # Finite numeric data is safe as a compact vector; special values need table cells.
            if np.all(np.isfinite(array)):
                return OperationResultTypeName.VECTOR, array.tolist()
            table = Table(
                columns=["Index", "Value"],
                rows=[
                    [index + 1, _table_cell(item)]
                    for index, item in enumerate(array)
                ],
            )
            return OperationResultTypeName.TABLE, table

        if np.issubdtype(array.dtype, np.str_) or np.issubdtype(
            array.dtype, np.bytes_
        ):
            # Text arrays are categorical values rather than numeric vectors.
            return (
                OperationResultTypeName.CATEGORICAL_VECTOR,
                [str(item) for item in array],
            )

        if all(_is_numeric_cell(item) for item in array):
            return _normalize_array(np.asarray(array.tolist()))

        return (
            OperationResultTypeName.CATEGORICAL_VECTOR,
            [str(item) for item in array],
        )

    if array.ndim == 2:
        if np.issubdtype(array.dtype, np.number) and np.all(np.isfinite(array)):
            # Finite numeric matrices can be sent as nested JSON lists.
            return OperationResultTypeName.MATRIX, array.tolist()

        # Mixed or non-finite matrices need explicit row/column labels and safe cells.
        columns = ["Observation"] + [
            f"Variable {index + 1}" for index in range(array.shape[1])
        ]
        rows = [
            [row_index + 1] + [_table_cell(cell) for cell in row]
            for row_index, row in enumerate(array)
        ]
        return OperationResultTypeName.TABLE, Table(columns=columns, rows=rows)

    raise ValueError("Operation results cannot contain arrays above 2 dimensions.")





def _complex_array_table(
    array: np.ndarray,
) -> tuple[OperationResultTypeName, Table]:
    # JSON has no complex number type, so expose each number's real and imaginary parts.
    if array.ndim == 1:
        table = Table(
            columns=["Index", "Real Part", "Imaginary Part"],
            rows=[
                [index + 1, float(item.real), float(item.imag)]
                for index, item in enumerate(array)
            ],
        )
    elif array.ndim == 2:
        table = Table(
            columns=["Row", "Column", "Real Part", "Imaginary Part"],
            rows=[
                [row + 1, column + 1, float(item.real), float(item.imag)]
                for row, values in enumerate(array)
                for column, item in enumerate(values)
            ],
        )
    else:
        raise ValueError("Complex operation results must be one- or two-dimensional.")

    return OperationResultTypeName.TABLE, table


def _table_cell(value: Any) -> int | float | str | None:
    # Keep every cell compatible with the table schema and ordinary JSON encoding.
    if value is None:
        return None

    if isinstance(value, np.generic):
        value = value.item()

    if isinstance(value, bool):
        # Represent booleans as text because table cells are not boolean-typed.
        return "True" if value else "False"

    if isinstance(value, complex):
        return _format_complex(value)

    if isinstance(value, (int, float)):
        # NaN becomes null; infinities get explicit text because JSON rejects them.
        if isinstance(value, float) and not math.isfinite(value):
            return None if math.isnan(value) else _format_non_finite(value)
        return value

    return str(value)





def _is_numeric_cell(value: Any) -> bool:
    # NumPy scalar wrappers need unwrapping before testing their Python type.
    if isinstance(value, np.generic):
        value = value.item()
    # bool subclasses int, but it should be handled as a category, not a number.
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _format_non_finite(value: float) -> str:
    # Give non-finite results readable labels instead of invalid JSON numeric tokens.
    if math.isnan(value):
        return "Not a number"
    return "Infinity" if value > 0 else "-Infinity"


def _format_complex(value: complex) -> str:
    # Use i notation and preserve the sign without producing strings like 2+-3i.
    sign = "+" if value.imag >= 0 else "-"
    return f"{value.real:g}{sign}{abs(value.imag):g}i"








def _recommended_visual(
    operation_id: str,
    result_type: OperationResultTypeName,
) -> RecommendedVisual:
    # Prefer an operation-specific chart when its result has a natural visualization.
    if operation_id in {"mean", "median", "mode", "max", "min", "range"}:
        return RecommendedVisual.BAR

    if operation_id in {
        "frequency_distribution",
        "grouped_sum",
        "grouped_product",
        "grouped_count",
        "grouped_count_distinct",
        "grouped_mean",
        "grouped_min",
        "grouped_max",
        "grouped_median",
        "aggregate_sum",
        "aggregate_product",
        "aggregate_mean",
        "aggregate_min",
        "aggregate_max",
        "aggregate_median",
    }:
        # Grouped summaries and frequencies are category-to-value comparisons.
        return RecommendedVisual.BAR

    if operation_id.startswith(("rolling_", "cumulative_")) or operation_id in {
        "autocorrelation",
        "moving_count",
    }:
        # These results are ordered by observation or lag, so a line chart fits.
        return RecommendedVisual.LINE

    if operation_id in {"covariance_matrix", "correlation_matrix", "partial_correlation"}:
        # Pairwise association results are naturally read as a color-coded grid.
        return RecommendedVisual.HEATMAP

    if operation_id in {
        "principal_component_analysis",
        "simple_linear_regression",
        "multiple_linear_regression",
        "regression_residuals",
        "logistic_regression",
    }:
        # Regression and component analyses compare or model numeric dimensions.
        return RecommendedVisual.SCATTER

    # For all other operations, choose a generic visual from the normalized data shape.
    if result_type == OperationResultTypeName.MATRIX:
        return RecommendedVisual.HEATMAP
    if result_type == OperationResultTypeName.TABLE:
        return RecommendedVisual.TABLE
    if result_type in {
        OperationResultTypeName.VECTOR,
        OperationResultTypeName.CATEGORICAL_VECTOR,
    }:
        return RecommendedVisual.BAR
    if result_type == OperationResultTypeName.TEXT:
        return RecommendedVisual.TEXT
    return RecommendedVisual.NUMBER






def _combine_variable_arrays(
    operands: list[np.ndarray | float | int],
    start: int,
    end: int | None = None,
) -> np.ndarray:
    # Select only this operand group's variables before validating their shared shape.
    variables = operands[start:end]

    if not variables:
        raise ValueError("At least one numerical variable is required.")

    arrays = []

    for index, variable in enumerate(variables, start=start):
        array = np.asarray(variable)

        # A variable represents one column of observations; reject nested or scalar data.
        if array.ndim != 1:
            raise ValueError(
                f"Operand at index {index} must be a one-dimensional array."
            )

        if array.size == 0:
            raise ValueError(
                f"Operand at index {index} cannot be empty."
            )

        if not np.issubdtype(array.dtype, np.number):
            raise TypeError(
                f"Operand at index {index} must contain numerical data."
            )

        # NaN and infinity can invalidate many numerical operations and checks.
        if not np.all(np.isfinite(array)):
            raise ValueError(
                f"Operand at index {index} contains non-finite values."
            )

        arrays.append(array)

    if len({array.size for array in arrays}) != 1:
        raise ValueError(
            "All numerical variables must have the same number of observations."
        )

    # Stack each variable as a column, preserving each observation as a row.
    return np.column_stack(arrays)







def resolve_operand(
    operand: OperationRequestOperand,
    app_state: Any,
    filtered_datasets: dict[UUID, DatasetData] | None = None,
) -> Any:
    # Scalars arrive as values; resource types arrive as IDs that must be looked up.
    match operand.type:
        case "scalar":
            return operand.value

        case "variable":
            # Variable data must come from the already-filtered dataset passed by the service.
            variable_id = operand.value

            if filtered_datasets is None or operand.dataset_id not in filtered_datasets:
                raise LookupError("Filtered dataset data not found.")

            dataset_data = filtered_datasets[operand.dataset_id]

            if variable_id not in dataset_data:
                raise LookupError("Variable data not found.")

            return dataset_data[variable_id]

        case "vector":
            # Vectors and matrices live in separate app-level stores.
            vector = app_state.vector_store.get(operand.value)

            if vector is None:
                raise LookupError("Vector not found.")

            return vector.data

        case "matrix":
            matrix = app_state.matrix_store.get(operand.value)

            if matrix is None:
                raise LookupError("Matrix not found.")

            return matrix.data


def resolve_operands(
    operands: list[OperationRequestOperand],
    app_state: Any,
    filtered_datasets: dict[UUID, DatasetData] | None = None,
) -> list[Any]:
    # Resolve each reference in order so it remains aligned with the operation definition.
    return [
        resolve_operand(operand, app_state, filtered_datasets)
        for operand in operands
    ]