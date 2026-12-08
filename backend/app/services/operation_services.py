from typing import Any
from uuid import UUID

from fastapi import HTTPException

from app.schemas.dataset_schemas import DatasetData
from app.schemas.operation_schemas.operation_definition import (
    AggregationCategory,
    LinearAlgebraCategory,
    OperationDomain,
    OperationRequest,
    OperationResponse,
    OperationResult,
    StatisticalCategory,
)
from app.services.operation_handlers.common import (
    resolve_operands,
)
from app.stores.resource_store import ResourceStore


async def handle_operation(
    request: OperationRequest,
    app_state: Any,
    results_store: ResourceStore[OperationResult],
) -> OperationResponse:
    filtered_datasets: dict[UUID, DatasetData] = {}

    try:
        for operand in request.operands:
            if operand.type != "variable":
                continue

            dataset_id = operand.dataset_id

            if dataset_id not in filtered_datasets:
                dataset = app_state.dataset_store.get(dataset_id)

                if dataset is None:
                    raise LookupError("Dataset not found.")

                filtered_datasets[dataset_id] = (
                    dataset.apply_dataset_filters()
                )

        operands = resolve_operands(
            request.operands,
            app_state,
            filtered_datasets,
        )

        result = _handle_domain(request, operands)

    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error

    except (TypeError, ValueError) as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    except ImportError as error:
        raise HTTPException(
            status_code=503,
            detail=f"An optional dependency required by this operation is unavailable: {error}.",
        ) from error

    results_store.add(result.id, result)
    return OperationResponse(operation_result=result)


def _handle_domain(
    request: OperationRequest,
    operands: list[Any],
) -> OperationResult:
    match request.domain:
        case OperationDomain.STATISTICS:
            return _handle_statistics(request, operands)
        case OperationDomain.LINEAR_ALGEBRA:
            return _handle_linear_algebra(request, operands)
        case OperationDomain.AGGREGATION:
            return _handle_aggregation(request, operands)
        case _:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported operation domain: {request.domain}.",
            )


def _handle_statistics(
    request: OperationRequest,
    operands: list[Any],
) -> OperationResult:
    match request.category:
        case StatisticalCategory.DESCRIPTIVE:
            from app.services.operation_handlers.statistics_descriptive import handle

            return handle(request, operands)
        case StatisticalCategory.INFERENTIAL:
            from app.services.operation_handlers.statistics_inferential import handle

            return handle(request, operands)
        case StatisticalCategory.MULTIVARIATE_ANALYSIS:
            from app.services.operation_handlers.statistics_multivariate_analysis import handle

            return handle(request, operands)
        case StatisticalCategory.CORRELATION:
            from app.services.operation_handlers.statistics_correlation import handle

            return handle(request, operands)
        case StatisticalCategory.REGRESSION_MODELING:
            from app.services.operation_handlers.statistics_regression_modeling import handle

            return handle(request, operands)
        case _:
            raise _category_domain_error(request)


def _handle_linear_algebra(
    request: OperationRequest,
    operands: list[Any],
) -> OperationResult:
    match request.category:
        case LinearAlgebraCategory.VECTOR:
            from app.services.operation_handlers.linear_algebra_vector import handle

            return handle(request, operands)
        case LinearAlgebraCategory.MATRIX:
            from app.services.operation_handlers.linear_algebra_matrix import handle

            return handle(request, operands)
        case LinearAlgebraCategory.LINEAR_SYSTEM:
            from app.services.operation_handlers.linear_algebra_linear_system import handle

            return handle(request, operands)
        case LinearAlgebraCategory.DECOMPOSITION:
            from app.services.operation_handlers.linear_algebra_decomposition import handle

            return handle(request, operands)
        case LinearAlgebraCategory.TRANSFORMATION:
            from app.services.operation_handlers.linear_algebra_transformation import handle

            return handle(request, operands)
        case _:
            raise _category_domain_error(request)


def _handle_aggregation(
    request: OperationRequest,
    operands: list[Any],
) -> OperationResult:
    match request.category:
        case AggregationCategory.NON_GROUPED:
            from app.services.operation_handlers.aggregation_non_grouped import handle

            return handle(request, operands)
        case AggregationCategory.GROUPED:
            from app.services.operation_handlers.aggregation_grouped import handle

            return handle(request, operands)
        case AggregationCategory.WINDOW:
            from app.services.operation_handlers.aggregation_window import handle

            return handle(request, operands)
        case _:
            raise _category_domain_error(request)


def _category_domain_error(request: OperationRequest) -> HTTPException:
    return HTTPException(
        status_code=400,
        detail=(
            f"Category '{request.category}' does not belong to "
            f"domain '{request.domain}'."
        ),
    )