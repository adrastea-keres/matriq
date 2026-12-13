from uuid import UUID

from fastapi import APIRouter, Depends, Response, status

from app.schemas.matrix_schemas import (
    Matrix,

    GetMatrixResponse,
    CreateMatrixResponse,
    CreateMatrixRequest,
    UpdateMatrixRequest,
    UpdateMatrixResponse
)
from app.services import matrix_services
from app.services.dependencies import get_matrix_store
from app.stores.resource_store import ResourceStore

matrix_router = APIRouter(
    prefix="/matrices",
    tags=["Matrix"],
)


@matrix_router.get("", response_model=list[GetMatrixResponse])
async def get_matrices(
        matrix_store: ResourceStore[Matrix] = Depends(get_matrix_store),
):
    return await matrix_services.get_matrices(matrix_store=matrix_store)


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



@matrix_router.delete(
    "/{matrix_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
)
async def delete_matrix(
        matrix_id: UUID,
        matrix_store: ResourceStore[Matrix] = Depends(get_matrix_store),
):
    return await matrix_services.delete_matrix(
        matrix_id=matrix_id,
        matrix_store=matrix_store,
    )