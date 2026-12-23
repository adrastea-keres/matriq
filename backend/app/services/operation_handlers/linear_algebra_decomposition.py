from app.schemas.operation_schemas.operation_definition import (
    AddOperationRequest,
    OperationResult,
)
from app.schemas.operation_schemas.operation_registries.linear_algebra_registries.decomposition_registry import (
    LINEAR_ALGEBRA_DECOMPOSITION_OPERATIONS,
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
        LINEAR_ALGEBRA_DECOMPOSITION_OPERATIONS,
        operand_names,
    )