from uuid import UUID

from fastapi import APIRouter, Depends

from app.schemas.vector_schemas import (
    Vector,

    CreateVectorResponse,
    CreateVectorRequest,
    UpdateVectorRequest,
    UpdateVectorResponse
)
from app.services import vector_services
from app.services.dependencies import get_vector_store
from app.stores.resource_store import ResourceStore

vector_router = APIRouter(
    prefix="/vector",
    tags=["Vector"],
)


@vector_router.post("", response_model=CreateVectorResponse)
async def create_matrix(
        request: CreateVectorRequest,
        vector_store: ResourceStore[Vector] = Depends(get_vector_store),
):
    return await vector_services.create_vector(
        request=request,
        vector_store=vector_store,
    )


@vector_router.patch("/{vector_id}", response_model=UpdateVectorResponse)
async def update_matrix(
        vector_id: UUID,
        request: UpdateVectorRequest,
        vector_store: ResourceStore[Vector] = Depends(get_vector_store),
):
    return await vector_services.update_vector(
        vector_id=vector_id,
        request=request,
        vector_store=vector_store,
    )



@vector_router.delete("/{vector_id}")
async def delete_vector(
        vector_id: UUID,
        vector_store: ResourceStore[Vector] = Depends(get_vector_store),
):
    return await vector_services.delete_vector(
        vector_id=vector_id,
        vector_store=vector_store,
    )