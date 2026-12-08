from io import BytesIO
from pathlib import Path
from typing import cast
from uuid import UUID

import numpy as np
import pandas as pd
from fastapi import HTTPException, UploadFile

from app.schemas.dataset_schemas import (
    Dataset,
    DatasetMetadata,
    DatasetVariable,

    UploadDatasetRequest,
    UploadDatasetResponse,
    UpdateDatasetResponse,
    UpdateDatasetRequest,
    UpdateDatasetVariableRequest,
    UpdateDatasetVariableResponse,
)
from app.stores.resource_store import ResourceStore





# ============================================================
# DATASET SERVICES
# ============================================================

async def upload_dataset(
        dataset_file: UploadFile,
        request: UploadDatasetRequest,
        dataset_store: ResourceStore[Dataset],
) -> UploadDatasetResponse:

    contents = await dataset_file.read()

    if dataset_file.filename is None:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file has no filename",
        )

    filename = dataset_file.filename.lower()
    extension = Path(filename).suffix

    # Parse the uploaded file.
    if extension == ".csv":
        df = cast(
            pd.DataFrame,
            pd.read_csv(BytesIO(contents)),
        )

    elif extension in (".xlsx", ".xls"):
        df = cast(
            pd.DataFrame,
            pd.read_excel(BytesIO(contents), sheet_name=0),
        )

    else:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file format. Upload CSV or Excel.",
        )

    # Count the total number of missing values.
    missing_values = int(df.isna().sum().sum())

    # Normalize the missing values into np.nan.
    df = df.astype(object).where(df.notna(), np.nan)

    # Perform listwise deletion.
    original_rows = len(df)
    df = df.dropna(axis=0, how="any")
    deleted_rows = original_rows - len(df)

    # Construct metadata.
    dataset_metadata = DatasetMetadata(
        filename=filename,
        format=extension.lstrip("."),
        observations=len(df),
        deleted_observations=deleted_rows,
        missing_values=missing_values,
        variables=[
            DatasetVariable(
                name=str(column),
                description=f"{column}: numerical",
                type="numerical",
            )
            for column in df.columns
        ],
    )

    # Convert columns into NumPy arrays. This is immutable.
    dataset_data = {
        variable.id: df.iloc[:, index].to_numpy()
        for index, variable in enumerate(dataset_metadata.variables)
    }

    # Construct the dataset for in-memory storage.
    dataset = Dataset(
        name=request.name,
        description=request.description,
        data=dataset_data,
        metadata=dataset_metadata,
        filters=[]
    )

    # Store dataset.
    dataset_store.add(dataset.id, dataset)

    return UploadDatasetResponse(
        dataset_id=dataset.id,
        metadata=dataset.metadata,
    )









async def update_dataset(
        dataset_id: UUID,
        request: UpdateDatasetRequest,
        dataset_store: ResourceStore[Dataset]
) -> UpdateDatasetResponse:
    dataset = dataset_store.get(dataset_id)
    if dataset is None:
        raise HTTPException(
            status_code=404,
            detail="Dataset not found."
        )

    if request.name is not None:
        dataset.name = request.name

    if request.description is not None:
        dataset.description = request.description

    updated_dataset = dataset_store.update(dataset.id, dataset)
    assert isinstance(updated_dataset, Dataset)

    return UpdateDatasetResponse(
        dataset_id=updated_dataset.id,
        updated_at=updated_dataset.metadata.updated_at
    )














async def update_dataset_variable(
        dataset_id: UUID,
        variable_id: UUID,
        request: UpdateDatasetVariableRequest,
        dataset_store: ResourceStore[Dataset]
) -> UpdateDatasetVariableResponse:
    dataset = dataset_store.get(dataset_id)
    if dataset is None:
        raise HTTPException(
            status_code=404,
            detail="Dataset not found."
        )

    variable = dataset.get_variable(variable_id)

    if variable is None:
        raise HTTPException(
            status_code=404,
            detail="Dataset variable not found."
        )

    if request.name is not None:
        variable.name = request.name

    if request.description is not None:
        variable.description = request.description

    updated_dataset = dataset_store.update(dataset_id, dataset)
    assert isinstance(update_dataset, Dataset)

    return UpdateDatasetVariableResponse(
        dataset_id=updated_dataset.id,
        variable_id=variable.id,
        updated_at=updated_dataset.metadata.updated_at
    )




async def delete_dataset(
        dataset_id: UUID,
        dataset_store: ResourceStore[Dataset],
) -> None:
    if not dataset_store.delete(dataset_id):
        raise HTTPException(
            status_code=404,
            detail="Dataset not found."
        )