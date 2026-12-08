from app.schemas.operation_schemas.operation_definition import (
    OperationRequest,
    OperationResult,
)
from app.schemas.operation_schemas.operation_registries.aggregate_registries.window_registry import (
    STATISTICAL_WINDOW_OPERATIONS,
)
from app.services.operation_handlers.common import dispatch_registered_operation


def handle(request: OperationRequest, operands: list[object]) -> OperationResult:
    return dispatch_registered_operation(
        request,
        operands,
        STATISTICAL_WINDOW_OPERATIONS,
    )