from typing import Any
from uuid import UUID

from fastapi import HTTPException

from app.schemas.dataset_schemas import DatasetData
from app.schemas.operation_schemas.operation_definition import (
    AggregationCategory,
    GetOperationDefinitionResponse,
    GetOperationResultResponse,
    AddOperationRequestOperand,

    LinearAlgebraCategory,
    OperationDomain,
    AddOperationRequest,
    AddOperationResponse,
    OperationResult,
    StatisticalCategory,
)
from app.schemas.operation_schemas.operation_registries.aggregate_registries.grouped_registry import (
    AGGREGATION_GROUPED_OPERATIONS,
)
from app.schemas.operation_schemas.operation_registries.aggregate_registries.non_grouped_registry import (
    AGGREGATION_NON_GROUPED_OPERATIONS,
)
from app.schemas.operation_schemas.operation_registries.aggregate_registries.window_registry import (
    STATISTICAL_WINDOW_OPERATIONS,
)
from app.schemas.operation_schemas.operation_registries.linear_algebra_registries.decomposition_registry import (
    LINEAR_ALGEBRA_DECOMPOSITION_OPERATIONS,
)
from app.schemas.operation_schemas.operation_registries.linear_algebra_registries.linear_system_registry import (
    LINEAR_ALGEBRA_LINEAR_SYSTEM_OPERATIONS,
)
from app.schemas.operation_schemas.operation_registries.linear_algebra_registries.matrix_registry import (
    LINEAR_ALGEBRA_MATRIX_OPERATIONS,
)
from app.schemas.operation_schemas.operation_registries.linear_algebra_registries.transformation_registry import (
    LINEAR_ALGEBRA_TRANSFORMATION_OPERATIONS,
)
from app.schemas.operation_schemas.operation_registries.linear_algebra_registries.vector_registry import (
    LINEAR_ALGEBRA_VECTOR_OPERATIONS,
)
from app.schemas.operation_schemas.operation_registries.statistical_registries.correlation_registry import (
    STATISTICS_CORRELATION_OPERATIONS,
)
from app.schemas.operation_schemas.operation_registries.statistical_registries.descriptive_registry import (
    STATISTICS_DESCRIPTIVE_OPERATIONS,
)
from app.schemas.operation_schemas.operation_registries.statistical_registries.inferential_registry import (
    STATISTICS_INFERENTIAL_OPERATIONS,
)
from app.schemas.operation_schemas.operation_registries.statistical_registries.multivariate_analysis_registry import (
    STATISTICS_MULTIVARIATE_ANALYSIS_OPERATIONS,
)
from app.schemas.operation_schemas.operation_registries.statistical_registries.regression_modeling_registry import (
    STATISTICS_REGRESSION_MODELING_OPERATIONS,
)
from app.stores.resource_store import ResourceStore


_OPERATION_DEFINITIONS = [
    *STATISTICS_DESCRIPTIVE_OPERATIONS,
    *STATISTICS_INFERENTIAL_OPERATIONS,
    *STATISTICS_MULTIVARIATE_ANALYSIS_OPERATIONS,
    *STATISTICS_CORRELATION_OPERATIONS,
    *STATISTICS_REGRESSION_MODELING_OPERATIONS,
    *LINEAR_ALGEBRA_VECTOR_OPERATIONS,
    *LINEAR_ALGEBRA_MATRIX_OPERATIONS,
    *LINEAR_ALGEBRA_LINEAR_SYSTEM_OPERATIONS,
    *LINEAR_ALGEBRA_DECOMPOSITION_OPERATIONS,
    *LINEAR_ALGEBRA_TRANSFORMATION_OPERATIONS,
    *AGGREGATION_NON_GROUPED_OPERATIONS,
    *AGGREGATION_GROUPED_OPERATIONS,
    *STATISTICAL_WINDOW_OPERATIONS,
]


async def get_operation_definitions() -> list[GetOperationDefinitionResponse]:
    return [
        GetOperationDefinitionResponse(
            id=definition.id,
            name=definition.name,
            description=definition.description,
            domain=definition.domain,
            category=definition.category,
            operands=definition.operands,
        )
        for definition in _OPERATION_DEFINITIONS
    ]


async def get_operation_results(
    results_store: ResourceStore[OperationResult],
) -> list[GetOperationResultResponse]:
    return [
        GetOperationResultResponse(
            operation_result_id=result.operation_result_id,
            name=result.name,
            description=result.description,

            domain=result.domain,
            category=result.category,
            operation_id=result.operation_id,
            operation_name=result.operation_name,
            operand_names=result.operand_names,

            filters_applied=result.filters_applied,
            result_items=result.result_items,
            metadata=result.metadata,
        )
        for result in results_store.get_all()
    ]


async def delete_operation_result(
    operation_result_id: UUID,
    results_store: ResourceStore[OperationResult],
) -> None:
    if not results_store.delete(operation_result_id):
        raise HTTPException(
            status_code=404,
            detail="Operation result not found.",
        )


# Basically just gets the names of the operands for the frontend.
# The backend uses it too. I believe it's primarily for messages.
def _get_operand_names(
    request: AddOperationRequest,
    app_state: Any,
) -> list[str | int | float]:
    # Keep one display name aligned
    # with each user-supplied operand.
    names: list[str | int | float] = []
    unnamed_counts: dict[str, int] = {}

    for operand in request.operands:
        name = None

        if operand.type == "variable":
            dataset = app_state.dataset_store.get(operand.dataset_id)
            variable = dataset.get_variable(operand.value) if dataset else None
            name = getattr(variable, "name", None)

        elif operand.type == "matrix":
            matrix = app_state.matrix_store.get(operand.value)
            name = getattr(matrix, "name", None)

        elif operand.type == "vector":
            vector = app_state.vector_store.get(operand.value)
            name = getattr(vector, "name", None)

        if operand.type == "scalar":
            # Scalars don't have names so we just append its value,
            # although the linter's screaming at us unsure if it's a UUID.
            assert isinstance(operand.value, int | float)
            names.append(operand.value)
            continue

        # I have no idea if this is even reachable.
        if not name or name.lower() == "untitled":
            unnamed_counts[operand.type] = unnamed_counts.get(operand.type, 0) + 1
            name = f"{operand.type.capitalize()} {unnamed_counts[operand.type]}"

        names.append(name)

    return names


async def add_operation(
    request: AddOperationRequest,
    app_state: Any,
    results_store: ResourceStore[OperationResult],
) -> AddOperationResponse:
    filtered_dataset_data: DatasetData | None = None
    filters_applied: list[str] = []

    try:
        # Extract all the variable operand UUIDs here then process them if any.
        variable_operands = [
            operand for operand in request.operands
            if operand.type == "variable"
        ]

        if variable_operands:
            # Now, the app practically only allows the user to configure variable operands
            # from the currently active dataset (and there can only be one dataset active at a time),
            # but that's a frontend state thing that we must validate.
            dataset_ids = {operand.dataset_id for operand in variable_operands}

            if len(dataset_ids) > 1:
                raise ValueError(
                    "All variable operands in one operation "
                    "must belong to the same dataset."
                )

            # Just get it.
            dataset_id = variable_operands[0].dataset_id
            dataset = app_state.dataset_store.get(dataset_id)

            if dataset is None:
                raise LookupError("Dataset not found.")

            filtered_dataset_data = dataset.apply_dataset_filters()

            # Get the names of active filters.
            filters_applied = [
                dataset_filter.name
                for dataset_filter in dataset.filters
                if dataset_filter.metadata.active
            ]

        resolved_operands = [
            _resolve_operand(operand, app_state, filtered_dataset_data)
            for operand in request.operands
        ]
        operand_names = _get_operand_names(request, app_state)

        operation_result = _handle_domain(request, resolved_operands, operand_names)
        operation_result.filters_applied = filters_applied

    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error

    except (TypeError, ValueError) as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    except ImportError as error:
        raise HTTPException(
            status_code=503,
            detail=f"An optional dependency required by this operation is unavailable: {error}.",
        ) from error

    results_store.add(operation_result.operation_result_id, operation_result)
    return AddOperationResponse(operation_result=operation_result)



def _resolve_operand(
    operand: AddOperationRequestOperand,
    app_state: Any,
    filtered_dataset_data: DatasetData | None = None,
) -> Any:
    """
    Scalars arrive as user-provided values, whereas
    resource types arrive as UUIDs that must be looked up.
    """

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


def _handle_domain(
    request: AddOperationRequest,
    resolved_operands: list[Any],
    operand_names: list[str | int | float],
) -> OperationResult:
    match request.domain:
        case OperationDomain.STATISTICS:
            return _handle_statistics(request, resolved_operands, operand_names)

        case OperationDomain.LINEAR_ALGEBRA:
            return _handle_linear_algebra(request, resolved_operands, operand_names)

        case OperationDomain.AGGREGATION:
            return _handle_aggregation(request, resolved_operands, operand_names)
        case _:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported operation domain: {request.domain}.",
            )




def _handle_statistics(
    request: AddOperationRequest,
    resolved_operands: list[Any],
    operand_names: list[str | int | float],
) -> OperationResult:
    match request.category:
        case StatisticalCategory.DESCRIPTIVE:
            from app.services.operation_handlers.statistics_descriptive import handle
            return handle(request, resolved_operands, operand_names)

        case StatisticalCategory.INFERENTIAL:
            from app.services.operation_handlers.statistics_inferential import handle
            return handle(request, resolved_operands, operand_names)

        case StatisticalCategory.MULTIVARIATE_ANALYSIS:
            from app.services.operation_handlers.statistics_multivariate_analysis import handle
            return handle(request, resolved_operands, operand_names)

        case StatisticalCategory.CORRELATION:
            from app.services.operation_handlers.statistics_correlation import handle
            return handle(request, resolved_operands, operand_names)

        case StatisticalCategory.REGRESSION_MODELING:
            from app.services.operation_handlers.statistics_regression_modeling import handle
            return handle(request, resolved_operands, operand_names)

        case _:
            raise _category_domain_error(request)




def _handle_linear_algebra(
    request: AddOperationRequest,
    resolved_operands: list[Any],
    operand_names: list[str | int | float],
) -> OperationResult:
    match request.category:
        case LinearAlgebraCategory.VECTOR:
            from app.services.operation_handlers.linear_algebra_vector import handle
            return handle(request, resolved_operands, operand_names)

        case LinearAlgebraCategory.MATRIX:
            from app.services.operation_handlers.linear_algebra_matrix import handle
            return handle(request, resolved_operands, operand_names)

        case LinearAlgebraCategory.LINEAR_SYSTEM:
            from app.services.operation_handlers.linear_algebra_linear_system import handle
            return handle(request, resolved_operands, operand_names)

        case LinearAlgebraCategory.DECOMPOSITION:
            from app.services.operation_handlers.linear_algebra_decomposition import handle
            return handle(request, resolved_operands, operand_names)

        case LinearAlgebraCategory.TRANSFORMATION:
            from app.services.operation_handlers.linear_algebra_transformation import handle
            return handle(request, resolved_operands, operand_names)

        case _:
            raise _category_domain_error(request)




def _handle_aggregation(
    request: AddOperationRequest,
    resolved_operands: list[Any],
    operand_names: list[str | int | float],
) -> OperationResult:
    match request.category:
        case AggregationCategory.NON_GROUPED:
            from app.services.operation_handlers.aggregation_non_grouped import handle
            return handle(request, resolved_operands, operand_names)

        case AggregationCategory.GROUPED:
            from app.services.operation_handlers.aggregation_grouped import handle
            return handle(request, resolved_operands, operand_names)

        case AggregationCategory.WINDOW:
            from app.services.operation_handlers.aggregation_window import handle
            return handle(request, resolved_operands, operand_names)

        case _:
            raise _category_domain_error(request)




def _category_domain_error(request: AddOperationRequest) -> HTTPException:
    return HTTPException(
        status_code=400,
        detail=(
            f"Category '{request.category}' does not belong to "
            f"domain '{request.domain}'."
        ),
    )