from datetime import datetime, timezone
from uuid import UUID, uuid4

import numpy as np
from pydantic import BaseModel, Field

from app.schemas.schemas_base import NO_NAME, NO_DESCRIPTION, NumpyArrayModel


# ============================================================
# VECTOR SCHEMAS
# ============================================================

class VectorMetadata(BaseModel):
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class Vector(NumpyArrayModel):
    id: UUID = Field(default_factory=uuid4)
    name: str | None = NO_NAME
    description: str | None = NO_DESCRIPTION

    data: np.ndarray
    metadata: VectorMetadata





# ============================================================
# HTTP SCHEMAS
# ============================================================

class CreateVectorRequest(BaseModel):
    name: str | None = None
    description: str | None = None
    data: str

class CreateVectorResponse(BaseModel):
    vector_id: UUID
    data: list[int | float]
    metadata: VectorMetadata




class UpdateVectorRequest(BaseModel):
    name: str | None = None
    description: str | None = None
    data: str

class UpdateVectorResponse(BaseModel):
    vector_id: UUID
    data: list[int | float]
    metadata: VectorMetadata
