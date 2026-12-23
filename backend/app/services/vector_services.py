from uuid import UUID
from fastapi import HTTPException

import numpy as np

from app.schemas.vector_schemas import (
    Vector,
    VectorMetadata,
    GetVectorResponse,

    CreateVectorRequest,
    CreateVectorResponse,
)
from app.stores.resource_store import ResourceStore






# ============================================================
# VECTOR SERVICE HELPERS
# ============================================================

def _parse_vector_data(raw_data: str) -> np.ndarray:
    # Check string emptiness
    if not raw_data or not raw_data.strip():
        raise ValueError("Vector cannot be empty.")

    values = raw_data.split(",")

    try:
        vector_data = np.array(
            [float(value.strip()) for value in values],
            dtype=np.float64
        )
    except ValueError:
        raise ValueError("Vector contains an invalid numerical value.")

    # Ensure all values are finite
    if not np.isfinite(vector_data).all():
        raise ValueError("Vector must contain only finite numbers.")

    return vector_data






# ============================================================
# VECTOR SERVICES
# ============================================================

async def get_vectors(
        vector_store: ResourceStore[Vector],
) -> list[GetVectorResponse]:
    return [
        GetVectorResponse(
            vector_id=vector.vector_id,
            name=vector.name,
            data=vector.data.tolist(),
            metadata=vector.metadata,
        )
        for vector in vector_store.get_all()
    ]


async def create_vector(
        request: CreateVectorRequest,
        vector_store: ResourceStore[Vector],
) -> CreateVectorResponse:

    vector_data = _parse_vector_data(request.data)

    vector_metadata = VectorMetadata()
    vector = Vector(
        name=request.name,
        data=vector_data,
        metadata=vector_metadata,
    )

    vector_store.add(vector.vector_id, vector)

    return CreateVectorResponse(
        vector_id=vector.vector_id,
        data=vector.data.tolist(),
        metadata=vector.metadata,
    )


async def delete_vector(
        vector_id: UUID,
        vector_store: ResourceStore[Vector],
) -> None:
    if not vector_store.delete(vector_id):
        raise HTTPException(
            status_code=404,
            detail="Vector not found."
        )