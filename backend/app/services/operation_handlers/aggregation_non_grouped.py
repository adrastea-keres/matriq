from app.schemas.operation_schemas.operation_definition import (
    AddOperationRequest,
    OperationResult,
)
from app.schemas.operation_schemas.operation_registries.aggregate_registries.non_grouped_registry import (
    AGGREGATION_NON_GROUPED_OPERATIONS,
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
        AGGREGATION_NON_GROUPED_OPERATIONS,
        operand_names,
    )