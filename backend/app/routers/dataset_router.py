from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    Response,
    UploadFile,
    File,
    Form,
    status,
)

from app.routers.filter_router import filters_router
from app.schemas.dataset_schemas import (
    Dataset,
    DatasetVariable,

    GetDatasetResponse,
    UploadDatasetRequest,
    UploadDatasetResponse,
    UpdateDatasetResponse,
    UpdateDatasetRequest,
    UpdateDatasetVariableRequest,
    UpdateDatasetVariableResponse,
)
from app.services import dataset_services
from app.services.dependencies import get_dataset_store
from app.stores.resource_store import ResourceStore

datasets_router = APIRouter(
    prefix="/datasets",
    tags=["Datasets"]
)

datasets_router.include_router(filters_router)

@datasets_router.get("", response_model=list[GetDatasetResponse])
async def get_datasets(
        dataset_store: ResourceStore[Dataset] = Depends(get_dataset_store)
):
    return await dataset_services.get_datasets(
        dataset_store=dataset_store
    )


@datasets_router.get("/{dataset_id}", response_model=list[DatasetVariable])
async def get_dataset_variables(
        dataset_id: UUID,
        dataset_store: ResourceStore[Dataset] = Depends(get_dataset_store)
):
    return await dataset_services.get_dataset_variables(
        dataset_id=dataset_id,
        dataset_store=dataset_store
    )


@datasets_router.post("", response_model=UploadDatasetResponse)
async def upload_dataset(
        dataset_file: UploadFile = File(...),
        request: UploadDatasetRequest = Form(...),
        dataset_store: ResourceStore[Dataset] = Depends(get_dataset_store)
):
    return await dataset_services.upload_dataset(
        dataset_file=dataset_file,
        request=request,
        dataset_store=dataset_store
    )

@datasets_router.patch("/{dataset_id}", response_model=UpdateDatasetResponse)
async def update_dataset(
        dataset_id: UUID,
        request: UpdateDatasetRequest,
        dataset_store: ResourceStore[Dataset] = Depends(get_dataset_store)
):
    return await dataset_services.update_dataset(
        dataset_id=dataset_id,
        request=request,
        dataset_store=dataset_store
    )

@datasets_router.patch("/{dataset_id}/variable/{variable_id}", response_model=UpdateDatasetVariableResponse)
async def update_dataset_variable(
        dataset_id: UUID,
        variable_id: UUID,
        request: UpdateDatasetVariableRequest,
        dataset_store: ResourceStore[Dataset] = Depends(get_dataset_store)
):
    return await dataset_services.update_dataset_variable(
        dataset_id=dataset_id,
        variable_id=variable_id,
        request=request,
        dataset_store=dataset_store
    )

@datasets_router.delete(
    "/{dataset_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
)
async def delete_dataset(
        dataset_id: UUID,
        dataset_store: ResourceStore[Dataset] = Depends(get_dataset_store)
) -> None:
    await dataset_services.delete_dataset(
        dataset_id=dataset_id,
        dataset_store=dataset_store,
    )