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

    GetDatasetResponse,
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

async def get_datasets(
        dataset_store: ResourceStore[Dataset],
) -> list[GetDatasetResponse]:
    return [
        GetDatasetResponse(
            dataset_id=dataset.id,
            title=dataset.title,
            metadata=dataset.metadata,
        )
        for dataset in dataset_store.get_all()
    ]


async def get_dataset_variables(
        dataset_id: UUID,
        dataset_store: ResourceStore[Dataset],
) -> list[DatasetVariable]:
    dataset = dataset_store.get(dataset_id)
    if dataset is None:
        raise HTTPException(
            status_code=404,
            detail="Dataset not found."
        )

    return dataset.metadata.variables


def _parse_numeric_column(values: pd.Series) -> pd.Series | None:
    # Accept plain numbers and correctly grouped thousands separators.
    non_missing = values.dropna()
    if non_missing.empty:
        return None

    normalized = non_missing.astype("string").str.strip()
    plain_number = normalized.str.fullmatch(
        r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
    )
    grouped_number = normalized.str.fullmatch(
        r"[+-]?\d{1,3}(?:,\d{3})+(?:\.\d*)?(?:[eE][+-]?\d+)?"
    )

    # Do not silently interpret malformed values such as "1,2" as 12.
    if not (plain_number | grouped_number).all():
        return None

    parsed_values = pd.to_numeric(
        normalized.str.replace(",", "", regex=False),
        errors="coerce",
    )
    if parsed_values.isna().any():
        return None

    # Preserve missing entries so they can be handled by the existing row deletion.
    numeric_values = pd.Series(np.nan, index=values.index, dtype=np.float64)
    numeric_values.loc[non_missing.index] = parsed_values.to_numpy(dtype=np.float64)
    return numeric_values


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

    # Trim whitespace from text cells before classifying and storing their values.
    df = df.apply(
        lambda column: column.map(
            lambda value: value.strip() if isinstance(value, str) else value
        )
    )

    # Count the total number of missing values.
    missing_values = int(df.isna().sum().sum())

    # Infer each variable's type from its non-missing values before normalizing or deleting rows.
    variable_types = []
    numeric_columns = []
    for index in range(len(df.columns)):
        numeric_column = _parse_numeric_column(df.iloc[:, index])
        numeric_columns.append(numeric_column)
        variable_types.append(
            "numerical" if numeric_column is not None else "categorical"
        )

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
                type=variable_types[index],
            )
            for index, column in enumerate(df.columns)
        ],
    )

    # Store recognized numerical columns as numeric arrays for downstream operations.
    dataset_data = {}
    for index, variable in enumerate(dataset_metadata.variables):
        numeric_column = numeric_columns[index]
        if numeric_column is not None:
            values = numeric_column.loc[df.index].to_numpy(dtype=np.float64)
        else:
            values = df.iloc[:, index].to_numpy()
        dataset_data[variable.id] = values

    # Construct the dataset for in-memory storage.
    dataset = Dataset(
        title=request.title,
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

    if request.title is not None:
        dataset.title = request.title

    updated_dataset = dataset_store.update(dataset.id, dataset)
    assert isinstance(updated_dataset, Dataset)

    return UpdateDatasetResponse(
        dataset_id=updated_dataset.id,
    )














async def update_dataset_variable(
        dataset_id: UUID,
        variable_id: UUID,
        request: UpdateDatasetVariableRequest,
        dataset_store: ResourceStore[Dataset]
) -> UpdateDatasetVariableResponse:
    print(request)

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

    variable.type = request.type

    updated_dataset = dataset_store.update(dataset_id, dataset)
    assert isinstance(updated_dataset, Dataset)

    return UpdateDatasetVariableResponse(
        dataset_id=updated_dataset.id,
        variable_id=variable.id,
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