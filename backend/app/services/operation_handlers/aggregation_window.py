from app.schemas.operation_schemas.operation_definition import (
    AddOperationRequest,
    OperationResult,
)
from app.schemas.operation_schemas.operation_registries.aggregate_registries.window_registry import (
    STATISTICAL_WINDOW_OPERATIONS,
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
        STATISTICAL_WINDOW_OPERATIONS,
        operand_names,
    )