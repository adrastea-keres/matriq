from datetime import datetime, timezone
from uuid import UUID, uuid4

import numpy as np
from pydantic import BaseModel, Field

from app.schemas.schemas_base import NO_NAME, NO_DESCRIPTION, NumpyArrayModel




# ============================================================
# MATRIX SCHEMAS
# ============================================================

class MatrixMetadata(BaseModel):
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class Matrix(NumpyArrayModel):
    id: UUID = Field(default_factory=uuid4)
    name: str | None = NO_NAME
    description: str | None = NO_DESCRIPTION

    data: np.ndarray
    metadata: MatrixMetadata





# ============================================================
# HTTP SCHEMAS
# ============================================================

class CreateMatrixRequest(BaseModel):
    name: str | None = None
    description: str | None = None
    data: str

class CreateMatrixResponse(BaseModel):
    matrix_id: UUID
    data: list[list[int | float]]
    metadata: MatrixMetadata




class UpdateMatrixRequest(BaseModel):
    name: str | None = None
    description: str | None = None
    data: str

class UpdateMatrixResponse(BaseModel):
    matrix_id: UUID
    data: list[list[int | float]]
    metadata: MatrixMetadata