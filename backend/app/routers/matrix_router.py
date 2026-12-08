from uuid import UUID

from fastapi import APIRouter, Depends

from app.schemas.matrix_schemas import (
    Matrix,

    CreateMatrixResponse,
    CreateMatrixRequest,
    UpdateMatrixRequest,
    UpdateMatrixResponse
)
from app.services import matrix_services
from app.services.dependencies import get_matrix_store
from app.stores.resource_store import ResourceStore

matrix_router = APIRouter(
    prefix="/matrix",
    tags=["Matrix"],
)


@matrix_router.post("", response_model=CreateMatrixResponse)
async def create_matrix(
        request: CreateMatrixRequest,
        matrix_store: ResourceStore[Matrix] = Depends(get_matrix_store),
):
    return await matrix_services.create_matrix(
        request=request,
        matrix_store=matrix_store,
    )


@matrix_router.patch("/{matrix_id}", response_model=UpdateMatrixResponse)
async def update_matrix(
        matrix_id: UUID,
        request: UpdateMatrixRequest,
        matrix_store: ResourceStore[Matrix] = Depends(get_matrix_store),
):
    return await matrix_services.update_matrix(
        matrix_id=matrix_id,
        request=request,
        matrix_store=matrix_store,
    )



@matrix_router.delete("/{matrix_id}")
async def delete_matrix(
        matrix_id: UUID,
        matrix_store: ResourceStore[Matrix] = Depends(get_matrix_store),
):
    return await matrix_services.delete_matrix(
        matrix_id=matrix_id,
        matrix_store=matrix_store,
    )