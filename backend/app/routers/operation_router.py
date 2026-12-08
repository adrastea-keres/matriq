from fastapi import APIRouter, Depends, Request as HttpRequest

from app.schemas.operation_schemas.operation_definition import (
    OperationResponse,
    OperationRequest,
    OperationResult,
)
from app.services.dependencies import get_operation_result_store
from app.services import operation_services
from app.stores.resource_store import ResourceStore

operation_router = APIRouter(
    prefix="/operations",
    tags=["Operations"]
)

@operation_router.post("", response_model=OperationResponse)
async def handle_operation(
        operation_request: OperationRequest,
        http_request: HttpRequest,
        results_store: ResourceStore[OperationResult] = Depends(get_operation_result_store)
):
    return await operation_services.handle_operation(
        request=operation_request,
        app_state=http_request.app.state,
        results_store=results_store,
    )