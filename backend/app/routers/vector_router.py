from uuid import UUID

from fastapi import APIRouter, Depends, Response, status

from app.schemas.vector_schemas import (
    Vector,

    GetVectorResponse,
    CreateVectorResponse,
    CreateVectorRequest,
    UpdateVectorRequest,
    UpdateVectorResponse
)
from app.services import vector_services
from app.services.dependencies import get_vector_store
from app.stores.resource_store import ResourceStore

vector_router = APIRouter(
    prefix="/vectors",
    tags=["Vector"],
)


@vector_router.get("", response_model=list[GetVectorResponse])
async def get_vectors(
        vector_store: ResourceStore[Vector] = Depends(get_vector_store),
):
    return await vector_services.get_vectors(vector_store=vector_store)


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



@vector_router.delete(
    "/{vector_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
)
async def delete_vector(
        vector_id: UUID,
        vector_store: ResourceStore[Vector] = Depends(get_vector_store),
):
    return await vector_services.delete_vector(
        vector_id=vector_id,
        vector_store=vector_store,
    )