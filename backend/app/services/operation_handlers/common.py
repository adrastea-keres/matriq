import math
import re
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

# Used for _result_items() because they're a bit special.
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




# Look up the selected registry entry; its domain and category were selected earlier.

def dispatch_registered_operation(
    request: OperationRequest,
    resolved_operands: list[Any],
    definitions: list[OperationDefinition],
    operand_names: list[str | int | float] | None = None,
) -> OperationResult:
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
    result_value = definition.associated_function(*operands)

    matrix_descriptions = _matrix_operand_descriptions(
        request.operands,
        resolved_operands,
        operand_names or [],
    )
    result_items = _result_items(
        definition,
        result_value,
        operand_names or [],
        matrix_descriptions,
    )

    return OperationResult(
        name=request.name or definition.name,
        description=request.description or definition.description,
        domain=request.domain,
        category=request.category,
        operation_id=request.operation_id,
        operation_name=definition.name,
        operand_names=operand_names or [],
        result_items=result_items,
        metadata=OperationResultMetadata(),
    )







# The request and resolved values must stay aligned in their original order.
def _prepare_operands(
    definition: OperationDefinition,
    request: OperationRequest,
    resolved_operands: list[Any],
) -> list[Any]:
    if len(request.operands) != len(resolved_operands):
        raise ValueError("Resolved operand count does not match the request.")

    prepared: list[Any] = []
    request_index = 0 # Tracks which operand in the request is currently being processed.

    # What this basically does is that it checks the resolved operands
    # against the operand definition of the operation. For example, an
    # operation like PCA wants the first-to-second-last operand variables
    # to be column-wise combined to one matrix for the associated function.
    for spec_index, spec in enumerate(definition.operands):

        # This calculates the minimum number of operands
        # that must be reserved for all subsequent specifications.
        minimum_after = sum(
            later_spec.operand_min
            for later_spec in definition.operands[spec_index + 1:]
        )

        # Calculate how many request operands belong to this specification.
        # Reserve the minimum required count for all later specifications.
        # For example, [height, weight, age, gender] can split as three
        # repeated values for the first specification and gender for the next.
        available = len(request.operands) - request_index
        count = available - minimum_after

        # We restrict the operand count to the specification's maximum.
        if spec.operand_max is not None:
            count = min(count, spec.operand_max)

        # We want the operand count to at least meet the specification's minimum.
        if count < spec.operand_min:
            raise ValueError(
                f"Operation '{definition.id}' requires at least "
                f"{spec.operand_min} operand(s) for '{spec.label}'."
            )

        # And of course we want to ensure that the operand
        # count is at most the specification's maximum.
        if spec.operand_max is not None and count > spec.operand_max:
            raise ValueError(
                f"Operation '{definition.id}' accepts at most "
                f"{spec.operand_max} operand(s) for '{spec.label}'."
            )

        # We extract the values and enforce the types.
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
            # Repeated variables become matrix columns for the associated function.
            prepared.append(
                _combine_variable_columns(
                    resolved_operands,
                    request_index,
                    end_index,
                    require_numeric=spec.type == OperandType.NUMERICAL_VAR,
                )
            )
        else:
            """
            If the operand specification has a maximum, or
            its expected type isn't "variable", the function
            simply appends the resolved values individually.

            extend() adds two arrays together, unlike append()
            which would add the entire values array to prepared lmao.
            """
            if spec.type == OperandType.NUMERICAL_VAR:
                prepared.extend(
                    _coerce_numeric_variable(value, request_index + offset)
                    for offset, value in enumerate(values)
                )
            else:
                prepared.extend(values)

        request_index = end_index

    if request_index != len(request.operands):
        raise ValueError(
            f"Operation '{definition.id}' received too many operands."
        )

    return prepared


def _coerce_numeric_variable(variable: Any, index: int) -> np.ndarray:
    # Convert numeric text to floats before numerical functions validate the array.
    array = np.asarray(variable)
    if np.issubdtype(array.dtype, np.number):
        return array

    try:
        return array.astype(np.float64)
    except (TypeError, ValueError, OverflowError):
        plain_number = re.compile(
            r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
        )
        grouped_number = re.compile(
            r"[+-]?\d{1,3}(?:,\d{3})+(?:\.\d*)?(?:[eE][+-]?\d+)?"
        )
        values = []

        for value in array:
            if isinstance(value, (str, np.str_)):
                value = str(value).strip()
                if grouped_number.fullmatch(value):
                    value = value.replace(",", "")
                elif not plain_number.fullmatch(value):
                    raise TypeError(
                        f"Operand at index {index} must contain numerical data."
                    )
            values.append(value)

        try:
            return np.asarray(values, dtype=np.float64)
        except (TypeError, ValueError, OverflowError) as error:
            raise TypeError(
                f"Operand at index {index} must contain numerical data."
            ) from error





def _combine_variable_columns(
    operands: list[Any],
    start_index: int,
    end_index: int | None = None,
    *,
    require_numeric: bool = False,
) -> np.ndarray:
    # Select one variable group from the resolved operand list.
    variables = operands[start_index:end_index]
    arrays = []

    if not variables:
        raise ValueError("At least one variable is required.")

    for index, variable in enumerate(variables, start=start_index):
        array = np.asarray(variable)

        # Each selected variable represents one observation column, not a matrix.
        if array.ndim != 1:
            raise ValueError(
                f"Operand at index {index} must be "
                "a one-dimensional array."
            )

        if array.size == 0:
            raise ValueError(f"Operand at index {index} cannot be empty.")

        if require_numeric:
            array = _coerce_numeric_variable(array, index)

            # NaN and infinity can invalidate numerical operations.
            if not np.all(np.isfinite(array)):
                raise ValueError(
                    f"Operand at index {index} contains non-finite values."
                )

        arrays.append(array)

    if len({array.size for array in arrays}) != 1:
        raise ValueError(
            "All variables must have the same number of observations."
        )

    # A shared observation count is required before stacking columns.
    return np.column_stack(arrays)





def _result_items(
    definition: OperationDefinition,
    result_value: Any,
    operand_names: list[str | int | float],
    matrix_descriptions: list[str] | None = None,
) -> list[OperationResultItem]:
    # Some scientific functions return structured objects or tuples, not one value.
    operation_id = definition.id
    matrix_descriptions = matrix_descriptions or []

    def make_item(label: str, value: Any) -> OperationResultItem:
        return _make_result_item(
            label,
            value,
            definition,
            operand_names,
            matrix_descriptions,
        )

    if hasattr(result_value, "statistic") and hasattr(result_value, "pvalue"):
        # Convert common statistical-test objects into separate labeled results.
        statistic_label = (
            "Correlation coefficient"
            if operation_id in {
                "pearson_correlation",
                "spearman_correlation",
                "kendall_tau",
            }
            else "Test statistic"
        )
        items = [
            make_item(statistic_label, result_value.statistic),
            make_item("P-value", result_value.pvalue),
        ]

        degrees_of_freedom = getattr(
            result_value,
            "df",
            getattr(result_value, "dof", None),
        )
        if degrees_of_freedom is not None:
            items.append(
                make_item("Degrees of freedom", degrees_of_freedom)
            )

        expected_frequencies = getattr(result_value, "expected_freq", None)
        if expected_frequencies is not None:
            items.append(
                make_item("Expected frequencies", expected_frequencies)
            )

        return items

    if operation_id == "frequency_distribution":
        # Keep categories and their counts together as a chartable two-column table.
        categories, frequencies = result_value
        table = Table(
            columns=["Value", "Frequency"],
            rows=[
                [_table_cell(category), _table_cell(frequency)]
                for category, frequency in zip(categories, frequencies)
            ],
        )
        return [
            make_item("Frequency Distribution", table)
        ]

    if operation_id.startswith("grouped_"):
        # Grouped operations return group labels alongside one or more result columns.
        groups, values = result_value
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
        return [
            make_item("Grouped Results", Table(columns=columns, rows=rows))
        ]

    if isinstance(result_value, tuple):
        # Explain interval tuples as one result; other tuples represent distinct outputs.
        if operation_id in {"confidence_interval", "proportion_confidence_interval"}:
            return [
                make_item("Confidence Interval", list(result_value))
            ]

        labels = _DECOMPOSITION_LABELS.get(operation_id)
        if labels is None:
            labels = tuple(
                f"Result {index + 1}" for index in range(len(result_value))
            )

        return [
            make_item(
                labels[index] if index < len(labels) else f"Result {index + 1}",
                item,
            )
            for index, item in enumerate(result_value)
        ]

    if operation_id == "system_solution_count":
        # Replace numeric sentinel values with text that is meaningful to users.
        if np.isinf(result_value):
            result_value = "Infinitely many solutions"
        elif result_value == 0:
            result_value = "No solutions"
        elif result_value == 1:
            result_value = "One solution"

    if isinstance(result_value, (bool, np.bool_)):
        result_value = "Yes" if result_value else "No"

    return [
        make_item(definition.name, result_value)
    ]






def _make_result_item(
    label: str,
    value: Any,
    definition: OperationDefinition,
    operand_names: list[str | int | float],
    matrix_descriptions: list[str],
) -> OperationResultItem:
    # Normalize the value first so the API type matches the JSON-ready representation.
    result_type, normalized_value = _normalize_value(value)
    return OperationResultItem(
        type=result_type,
        label=label,
        interpretation=_interpret_result(
            label,
            definition,
            operand_names,
            matrix_descriptions,
            value,
        ),
        value=normalized_value,
        recommended_visual=_recommended_visual(definition.id, result_type),
    )


def _interpret_result(
    label: str,
    definition: OperationDefinition,
    operand_names: list[str | int | float],
    matrix_descriptions: list[str],
    value: Any,
) -> str:
    # Keep common descriptive-statistic interpretations short and specific.
    descriptive_meanings = {
        "mean": "arithmetic mean",
        "median": "median",
        "mode": "most frequently occurring value",
        "max": "maximum value",
        "min": "minimum value",
        "range": "range",
        "variance": "population variance",
        "standard_deviation": "population standard deviation",
        "quantile": "requested percentile value",
        "interquartile_range": "interquartile range",
        "skewness": "skewness",
        "kurtosis": "kurtosis",
    }
    source = _join_operand_names(operand_names)
    meaning = descriptive_meanings.get(definition.id)

    if meaning is not None:
        return f"The {meaning} of {source}."

    if definition.id.startswith("aggregate_"):
        aggregate_meanings = {
            "aggregate_sum": "sum",
            "aggregate_product": "product",
            "aggregate_count": "number of non-missing observations",
            "aggregate_count_distinct": "number of distinct non-missing values",
            "aggregate_mean": "arithmetic mean",
            "aggregate_min": "minimum value",
            "aggregate_max": "maximum value",
            "aggregate_median": "median",
        }
        aggregate_meaning = aggregate_meanings.get(definition.id, "aggregate")
        return f"The {aggregate_meaning} of {source}."

    if definition.id.startswith("grouped_"):
        grouping_variable = (
            str(operand_names[0])
            if operand_names
            else "the selected group"
        )
        target_names = _join_operand_names(operand_names[1:])
        grouped_meanings = {
            "grouped_sum": "sum",
            "grouped_product": "product",
            "grouped_count": "count of non-missing values",
            "grouped_count_distinct": "count of distinct values",
            "grouped_mean": "arithmetic mean",
            "grouped_min": "minimum value",
            "grouped_max": "maximum value",
            "grouped_median": "median",
        }
        grouped_meaning = grouped_meanings.get(definition.id, "summary")
        if definition.id in {"grouped_count", "grouped_count_distinct"}:
            return (
                f"The {grouped_meaning} for {target_names} within each "
                f"{grouping_variable} group."
            )
        return (
            f"The {grouped_meaning} of {target_names} within each "
            f"{grouping_variable} group."
        )

    if definition.id == "vector_add":
        return f"The vector sum of {source}."

    if definition.id == "vector_subtract":
        return f"The component-wise difference between {source}."

    if definition.id == "scalar_multiply":
        vector = str(operand_names[0]) if operand_names else "the vector"
        scalar = str(operand_names[1]) if len(operand_names) > 1 else "the scalar"
        return f"The vector formed by multiplying {vector} by {scalar}."

    if definition.id == "vector_magnitude":
        vector = str(operand_names[0]) if operand_names else "the selected vector"
        return f"The Euclidean magnitude of {vector}."

    if definition.id == "vector_normalize":
        vector = str(operand_names[0]) if operand_names else "the selected vector"
        return f"The unit-length version of {vector}, pointing in the same direction."

    if definition.id == "dot_product":
        return f"The dot product of {source}."

    if definition.id == "cross_product":
        return f"The cross product of {source}."

    if definition.id == "vector_angle":
        return f"The angle between {source}, measured in radians."

    if definition.id == "vector_projection":
        if len(operand_names) >= 2:
            return (
                f"The projection of {operand_names[0]} onto the direction of "
                f"{operand_names[1]}."
            )
        return f"The projection of {source}."

    if definition.id == "vector_distance":
        return f"The Euclidean distance between {source}."

    if definition.id == "matrix_multiply":
        output_shape = _matrix_dimensions(value)
        output = f"{output_shape} matrix" if output_shape else "matrix"
        if len(matrix_descriptions) >= 2:
            return (
                f"The {output} produced by multiplying matrices "
                f"{matrix_descriptions[0]} and {matrix_descriptions[1]}."
            )
        return f"The {output} produced by multiplying {source}."

    if definition.id == "matrix_add":
        output_shape = _matrix_dimensions(value)
        output = f"{output_shape} matrix" if output_shape else "matrix"
        if len(matrix_descriptions) >= 2:
            return (
                f"The {output} formed by adding matrices "
                f"{matrix_descriptions[0]} and {matrix_descriptions[1]}."
            )
        return f"The {output} formed by adding {source}."

    if definition.id == "matrix_subtract":
        output_shape = _matrix_dimensions(value)
        output = f"{output_shape} matrix" if output_shape else "matrix"
        if len(matrix_descriptions) >= 2:
            return (
                f"The {output} formed by subtracting matrix "
                f"{matrix_descriptions[1]} from matrix {matrix_descriptions[0]}."
            )
        return f"The {output} formed by subtracting the second matrix from the first."

    if definition.id == "matrix_scalar_multiply":
        output_shape = _matrix_dimensions(value)
        output = f"{output_shape} matrix" if output_shape else "matrix"
        matrix = matrix_descriptions[0] if matrix_descriptions else source
        scalar = str(operand_names[1]) if len(operand_names) > 1 else "the scalar"
        return f"The {output} formed by multiplying matrix {matrix} by {scalar}."

    if definition.id in {
        "determinant",
        "matrix_trace",
        "matrix_rank",
        "matrix_norm_frobenius",
    }:
        matrix = matrix_descriptions[0] if matrix_descriptions else source
        descriptions = {
            "determinant": "determinant",
            "matrix_trace": "trace",
            "matrix_rank": "rank",
            "matrix_norm_frobenius": "Frobenius norm",
        }
        return f"The {descriptions[definition.id]} of matrix {matrix}."

    if definition.id == "matrix_inverse":
        matrix = matrix_descriptions[0] if matrix_descriptions else source
        output_shape = _matrix_dimensions(value)
        shape = f"{output_shape} " if output_shape else ""
        return f"The {shape}inverse of matrix {matrix}."

    if definition.id in {"covariance_matrix", "correlation_matrix", "partial_correlation"}:
        kind = {
            "covariance_matrix": "covariance",
            "correlation_matrix": "correlation",
            "partial_correlation": "partial-correlation",
        }[definition.id]
        output_shape = _matrix_dimensions(value)
        shape = f"{output_shape} " if output_shape else ""
        return f"The {shape}{kind} matrix for {source}."

    if definition.id == "principal_component_analysis":
        output_shape = _matrix_dimensions(value)
        shape = f"{output_shape} " if output_shape else ""
        variables = _join_operand_names(operand_names[:-1])
        return (
            f"The {shape}matrix of principal-component scores for observations "
            f"described by {variables}."
        )

    if definition.id == "standardize_columns":
        output_shape = _matrix_dimensions(value)
        shape = f"{output_shape} " if output_shape else ""
        return f"The {shape}matrix of standardized values for {source}."

    if definition.id == "apply_linear_transformation" and len(operand_names) >= 2:
        matrix = (
            matrix_descriptions[0]
            if matrix_descriptions
            else str(operand_names[0])
        )
        return (
            f"The transformed vector obtained by applying matrix {matrix} to "
            f"vector {operand_names[1]}."
        )

    if definition.id == "compose_transformations" and len(matrix_descriptions) >= 2:
        return (
            f"The composite transformation matrix formed by applying "
            f"{matrix_descriptions[0]} and then {matrix_descriptions[1]}."
        )

    if definition.id == "identity_transformation":
        vector = str(operand_names[0]) if operand_names else "the selected vector"
        return f"{vector} unchanged by the identity transformation."

    if definition.id == "rotation_transformation" and operand_names:
        angle = operand_names[1] if len(operand_names) > 1 else "the selected angle"
        return f"The vector {operand_names[0]} rotated by {angle} radians."

    if definition.id == "reflection_transformation" and len(operand_names) >= 2:
        return (
            f"The reflection of vector {operand_names[1]} across the subspace "
            f"defined by {operand_names[0]}."
        )

    if definition.id == "scaling_transformation" and len(operand_names) >= 2:
        return (
            f"The vector {operand_names[1]} scaled by the factors in "
            f"{operand_names[0]}."
        )

    if definition.id.startswith("rolling_"):
        operation = definition.name.removeprefix("Rolling ").lower()
        variable = str(operand_names[0]) if operand_names else "the selected variable"
        window = operand_names[1] if len(operand_names) > 1 else "the selected size"
        return (
            f"The rolling {operation} of {variable} over consecutive "
            f"{window}-observation windows."
        )

    if definition.id.startswith("cumulative_"):
        operation = definition.name.removeprefix("Cumulative ").lower()
        variable = str(operand_names[0]) if operand_names else "the selected variable"
        return f"The cumulative {operation} of {variable} through the observations."

    if label == "Correlation coefficient":
        method = definition.name.lower().replace(" correlation", "").title()
        return f"The {method} correlation coefficient between {source}."

    if label == "Test statistic":
        return f"The test statistic for the {definition.name.lower()} using {source}."

    if label == "P-value":
        return (
            f"The probability, assuming the null hypothesis, of observing a result "
            f"at least as extreme as this one for the {definition.name.lower()}."
        )

    if label == "Degrees of freedom":
        return f"The degrees of freedom for the {definition.name.lower()}."

    if label == "Expected frequencies":
        return (
            f"The frequencies expected under the null hypothesis for "
            f"{definition.name}."
        )

    if definition.id == "confidence_interval":
        variable = operand_names[0] if operand_names else "the selected variable"
        if len(operand_names) > 1:
            confidence_level = _confidence_level_text(operand_names[1])
            return (
                f"The lower and upper bounds for the population mean of {variable} "
                f"at a {confidence_level} confidence level."
            )
        return f"The lower and upper bounds for the population mean of {variable}."

    if definition.id == "proportion_confidence_interval":
        confidence_level = (
            _confidence_level_text(operand_names[2])
            if len(operand_names) > 2
            else "the requested"
        )
        return (
            f"The lower and upper Wilson score bounds for the population proportion "
            f"at a {confidence_level} confidence level."
        )

    if definition.id == "quantile" and len(operand_names) > 1:
        return f"The {operand_names[1]} quantile of {operand_names[0]}."

    if definition.id == "frequency_distribution":
        return f"The count of each observed category in {source}."

    if definition.id == "system_solution_count":
        return f"The system has {str(value).lower()}."

    if definition.id in _DECOMPOSITION_LABELS:
        result_name = (
            label[0] + label[1:].lower()
            if label.split()[0].isupper()
            else label.lower()
        )
        return f"The {result_name} from the {definition.name.lower()} of {source}."

    if definition.id.startswith(("rolling_", "cumulative_", "moving_")):
        return f"The {label.lower()} calculated across observations of {source}."

    if definition.domain.value == "linear_algebra":
        output_shape = _matrix_dimensions(value)
        if output_shape:
            return (
                f"The {output_shape} matrix resulting from {definition.name.lower()} "
                f"of {source}."
            )
        return f"The {label.lower()} calculated from {source}."

    if definition.domain.value == "aggregation":
        return f"The {label.lower()} for {source}."

    if definition.domain.value == "statistics":
        return f"The {label.lower()} for {source}."

    return f"The {label.lower()} calculated from {source}."


def _join_operand_names(operand_names: list[str | int | float]) -> str:
    # Use natural language for one, two, or several selected operands.
    if not operand_names:
        return "the supplied inputs"
    names = [str(name) for name in operand_names]
    if len(names) == 1:
        return names[0]
    if len(names) == 2:
        return f"{names[0]} and {names[1]}"
    return f"{', '.join(names[:-1])}, and {names[-1]}"


def _matrix_operand_descriptions(
    request_operands: list[OperationRequestOperand],
    resolved_operands: list[Any],
    operand_names: list[str | int | float],
) -> list[str]:
    # Keep matrix dimensions aligned with the matrix names from the request.
    descriptions = []
    for operand, value, name in zip(
        request_operands,
        resolved_operands,
        operand_names,
    ):
        if operand.type != "matrix":
            continue

        dimensions = _matrix_dimensions(value)
        descriptions.append(f"{name} ({dimensions})" if dimensions else str(name))

    return descriptions


def _matrix_dimensions(value: Any) -> str | None:
    # Include dimensions only for actual two-dimensional values.
    try:
        shape = np.asarray(value).shape
    except (TypeError, ValueError):
        return None

    if len(shape) != 2:
        return None

    return f"{shape[0]}×{shape[1]}"


def _confidence_level_text(value: str | int | float) -> str:
    # Present proportions such as 0.95 in the more familiar percentage form.
    if isinstance(value, (int, float)) and 0 < value < 1:
        return f"{value * 100:g}%"
    return str(value)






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







# Scalars arrive as user-provided values, whereas
# resource types arrive as UUIDs that must be looked up.
def resolve_operand(
    operand: OperationRequestOperand,
    app_state: Any,
    filtered_dataset_data: DatasetData | None = None,
) -> Any:
    match operand.type:
        # Since scalars are user-provided, just ignore them.
        case "scalar":
            return operand.value

        # Variable data must come from the already-filtered dataset passed by the service.
        case "variable":
            variable_id = operand.value
            assert isinstance(variable_id, UUID)

            if filtered_dataset_data is None:
                raise LookupError("Filtered dataset data not found.")

            if variable_id not in filtered_dataset_data:
                raise LookupError("Variable data not found.")

            return filtered_dataset_data[variable_id]

        # Vectors and matrices live in separate app-level stores.
        case "vector":
            vector = app_state.vector_store.get(operand.value)

            if vector is None:
                raise LookupError("Vector not found.")

            return vector.data

        case "matrix":
            matrix = app_state.matrix_store.get(operand.value)

            if matrix is None:
                raise LookupError("Matrix not found.")

            return matrix.data


# Resolve each UUID reference in order so it
# remains aligned with the operation definition.
def resolve_operands(
    operands: list[OperationRequestOperand],
    app_state: Any,
    filtered_dataset_data: DatasetData | None = None,
) -> list[Any]:
    return [
        resolve_operand(operand, app_state, filtered_dataset_data)
        for operand in operands
    ]