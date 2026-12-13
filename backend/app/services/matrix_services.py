from uuid import UUID
from fastapi import HTTPException

import numpy as np

from app.schemas.matrix_schemas import (
    Matrix,
    MatrixMetadata,
    GetMatrixResponse,

    CreateMatrixRequest,
    CreateMatrixResponse,
    UpdateMatrixRequest,
    UpdateMatrixResponse,
)
from app.stores.resource_store import ResourceStore




# ============================================================
# MATRIX SERVICE HELPERS
# ============================================================

def _parse_matrix_data(raw_data: str) -> np.ndarray:
    # Check string emptiness
    if not raw_data or not raw_data.strip():
        raise ValueError("Matrix cannot be empty.")

    temp_matrix = []

    # Parse each row into the temporary matrix
    for row_idx, row in enumerate(raw_data.strip().splitlines(), start=1):
        values = row.split(",")

        if not row.strip():
            raise ValueError(f"Row {row_idx + 1} cannot be empty.")

        try:
            parsed_row = [
                float(value.strip())
                for value in values
            ]
        except ValueError:
            raise ValueError(
                f"Invalid numerical value in row {row_idx + 1}."
            )

        temp_matrix.append(parsed_row)

    # Check that all rows have the same number of columns.
    if any(len(row) != len(temp_matrix[0]) for row in temp_matrix):
        raise ValueError("Matrix rows must have equal lengths.")

    matrix_data = np.array(temp_matrix, dtype=np.float64)

    # Reject NaN and infinity.
    if not np.isfinite(matrix_data).all():
        raise ValueError("Matrix must contain only finite numbers.")

    return matrix_data





# ============================================================
# MATRIX SERVICES
# ============================================================

async def get_matrices(
        matrix_store: ResourceStore[Matrix],
) -> list[GetMatrixResponse]:
    return [
        GetMatrixResponse(
            matrix_id=matrix.id,
            name=matrix.name,
            data=matrix.data.tolist(),
            metadata=matrix.metadata,
        )
        for matrix in matrix_store.get_all()
    ]


async def create_matrix(
    request: CreateMatrixRequest,
    matrix_store: ResourceStore[Matrix],
) -> CreateMatrixResponse:

    matrix_data = _parse_matrix_data(request.data)

    matrix_metadata = MatrixMetadata()
    matrix = Matrix(
        name=request.name,
        data=matrix_data,
        metadata=matrix_metadata,
    )

    matrix_store.add(matrix.id, matrix)

    return CreateMatrixResponse(
        matrix_id=matrix.id,
        data=matrix.data.tolist(),
        metadata=matrix.metadata,
    )




async def update_matrix(
        matrix_id: UUID,
        request: UpdateMatrixRequest,
        matrix_store: ResourceStore[Matrix],
) -> UpdateMatrixResponse:
    matrix = matrix_store.get(matrix_id)
    if matrix is None:
        raise HTTPException(
            status_code=404,
            detail="Matrix not found."
        )

    matrix.name = request.name

    matrix.data = _parse_matrix_data(request.data)

    updated_matrix = matrix_store.update(matrix.id, matrix)
    assert isinstance(updated_matrix, Matrix)

    return UpdateMatrixResponse(
        matrix_id=updated_matrix.id,
        data=updated_matrix.data.tolist(),
        metadata=updated_matrix.metadata,
    )


async def delete_matrix(
        matrix_id: UUID,
        matrix_store: ResourceStore[Matrix],
) -> None:
    if not matrix_store.delete(matrix_id):
        raise HTTPException(
            status_code=404,
            detail="Matrix not found."
        )