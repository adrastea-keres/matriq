from app.schemas.operation_schemas.operation_definition import (
    AddOperationRequest,
    OperationResult,
)
from app.schemas.operation_schemas.operation_registries.linear_algebra_registries.transformation_registry import (
    LINEAR_ALGEBRA_TRANSFORMATION_OPERATIONS,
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
        LINEAR_ALGEBRA_TRANSFORMATION_OPERATIONS,
        operand_names,
    )