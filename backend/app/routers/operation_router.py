from uuid import UUID

from fastapi import APIRouter, Depends, Request as HttpRequest, Response, status

from app.schemas.operation_schemas.operation_definition import (
    GetOperationDefinitionResponse,
    GetOperationResultResponse,
    AddOperationResponse,
    AddOperationRequest,
    OperationResult,
)
from app.services.dependencies import get_operation_result_store
from app.services import operation_services
from app.stores.resource_store import ResourceStore

operation_router = APIRouter(
    prefix="/operations",
    tags=["Operations"]
)

@operation_router.get(
        "",
        response_model=list[GetOperationDefinitionResponse],
)
async def get_operation_definitions():
    return await operation_services.get_operation_definitions()


@operation_router.get(
        "/results",
        response_model=list[GetOperationResultResponse],
)
async def get_operation_results(
        results_store: ResourceStore[OperationResult] = Depends(get_operation_result_store),
):
    return await operation_services.get_operation_results(results_store)


@operation_router.post(
        "",
        response_model=AddOperationResponse,
)
async def add_operation(
        add_operation_request: AddOperationRequest,
        http_request: HttpRequest, # Just for accessing the stores.
        results_store: ResourceStore[OperationResult] = Depends(get_operation_result_store)
):
    return await operation_services.add_operation(
        request=add_operation_request,
        app_state=http_request.app.state,
        results_store=results_store,
    )





@operation_router.delete(
        "/results/{operation_result_id}",
        status_code=status.HTTP_204_NO_CONTENT,
        response_class=Response,
)
async def delete_operation_result(
        operation_result_id: UUID,
        results_store: ResourceStore[OperationResult] = Depends(get_operation_result_store),
) -> None:
    await operation_services.delete_operation_result(
        operation_result_id=operation_result_id,
        results_store=results_store,
    )