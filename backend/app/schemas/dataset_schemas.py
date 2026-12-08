from datetime import datetime, timezone
from uuid import UUID, uuid4
from typing import Literal

from pydantic import BaseModel, Field
import numpy as np

from app.schemas.filter_schemas import DatasetFilter
from app.schemas.schemas_base import NO_NAME, NO_DESCRIPTION, NumpyArrayModel




# ============================================================
# DATASET VARIABLE SCHEMAS
# ============================================================

type VariableType = Literal["identifier", "numerical", "categorical"]

class DatasetVariable(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    name: str # Must have a name
    description: str = NO_DESCRIPTION
    type: VariableType



# ============================================================
# DATASET SCHEMAS
# ============================================================

class DatasetMetadata(BaseModel):
    filename: str
    format: str

    observations: int
    deleted_observations: int
    missing_values: int
    variables: list[DatasetVariable]

    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

type DatasetData = dict[UUID, np.ndarray]

class Dataset(NumpyArrayModel):
    id: UUID = Field(default_factory=uuid4)
    name: str | None = NO_NAME
    description: str | None = NO_DESCRIPTION

    data: DatasetData
    metadata: DatasetMetadata
    filters: list[DatasetFilter]

    def get_variable(
            self,
            variable_id: UUID,
    ) -> DatasetVariable | None:
        return next(
            (
                variable
                for variable in self.metadata.variables
                if variable.id == variable_id
            ),
            None,
        )

    def get_filter(
            self,
            filter_id: UUID
    ) -> DatasetFilter | None:
        return next(
            (
                dataset_filter
                for dataset_filter in self.filters
                if dataset_filter.id == filter_id
            ),
            None,
        )

    def apply_dataset_filters(self) -> DatasetData:
        # Initialize a Boolean mask with all observations included.
        combined_mask = np.ones(
            self.metadata.observations,
            dtype=bool,
        )

        # Apply each active dataset filter.
        for dataset_filter in self.filters:
            if not dataset_filter.metadata.active:
                continue

            # Create a Boolean mask for the observations matching this filter.
            filter_mask = np.zeros(
                self.metadata.observations,
                dtype=bool,
            )

            filter_mask[dataset_filter.result_cache] = True

            # Combine the filter results using logical AND.
            combined_mask &= filter_mask

        # Apply the combined mask to every variable in the dataset.
        return {
            variable_id: values[combined_mask]
            for variable_id, values in self.data.items()
        }






# ============================================================
# HTTP SCHEMAS
# ============================================================

class UploadDatasetRequest(BaseModel):
    name: str | None = None
    description: str | None = None

class UploadDatasetResponse(BaseModel):
    metadata: DatasetMetadata
    dataset_id: UUID



class UpdateDatasetRequest(BaseModel):
    name: str | None = None
    description: str | None = None

class UpdateDatasetResponse(BaseModel):
    dataset_id: UUID
    updated_at: datetime



class UpdateDatasetVariableRequest(BaseModel):
    name: str | None = None
    description: str | None = None
    type: VariableType

class UpdateDatasetVariableResponse(BaseModel):
    dataset_id: UUID
    variable_id: UUID
    updated_at: datetime