from app.schemas.operation_schemas.operation_definition import (
    AddOperationRequest,
    OperationResult,
)
from app.schemas.operation_schemas.operation_registries.statistical_registries.regression_modeling_registry import (
    STATISTICS_REGRESSION_MODELING_OPERATIONS,
)
from app.services.operation_handlers.common import dispatch_registered_operation


def handle(
    request: AddOperationRequest,
    operands: list[object],
    operand_names: list[str | int | float],
) -> OperationResult:
    return dispatch_registered_operation(
        request,
        operands,
        STATISTICS_REGRESSION_MODELING_OPERATIONS,
        operand_names,
    )