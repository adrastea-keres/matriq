from uuid import UUID
from fastapi import APIRouter, Depends, Response, status

from app.schemas.dataset_schemas import Dataset
from app.schemas.filter_schemas import (
    GetFilterResponse,
    CreateFilterResponse,
    CreateFilterRequest,
    UpdateFilterRequest,
    UpdateFilterResponse,
)
from app.services import filter_services
from app.services.dependencies import get_dataset_store
from app.stores.resource_store import ResourceStore

filters_router = APIRouter(
    prefix="/{dataset_id}/filters",
    tags=["Dataset filters"]
)

@filters_router.get(
        "",
        response_model=list[GetFilterResponse],
)
async def get_filters(
        dataset_id: UUID,
        dataset_store: ResourceStore[Dataset] = Depends(get_dataset_store)
):
    return await filter_services.get_filters(
        dataset_id=dataset_id,
        dataset_store=dataset_store,
    )



@filters_router.post(
        "",
        response_model=CreateFilterResponse,
)
async def create_filter(
        dataset_id: UUID,
        request: CreateFilterRequest,
        dataset_store: ResourceStore[Dataset] = Depends(get_dataset_store)
):
    return await filter_services.create_filter(
        dataset_id=dataset_id,
        request=request,
        dataset_store=dataset_store
    )



@filters_router.patch(
        "/{filter_id}",
        response_model=UpdateFilterResponse,
)
async def update_filter(
        dataset_id: UUID,
        filter_id: UUID,
        request: UpdateFilterRequest,
        dataset_store: ResourceStore[Dataset] = Depends(get_dataset_store)
):
    return await filter_services.update_filter(
        dataset_id=dataset_id,
        filter_id=filter_id,
        request=request,
        dataset_store=dataset_store
    )




@filters_router.delete(
        "/{filter_id}",
        status_code=status.HTTP_204_NO_CONTENT,
        response_class=Response,
)
async def delete_filter(
        dataset_id: UUID,
        filter_id: UUID,
        dataset_store: ResourceStore[Dataset] = Depends(get_dataset_store),
) -> None:
    await filter_services.delete_filter(
        dataset_id=dataset_id,
        filter_id=filter_id,
        dataset_store=dataset_store,
    )