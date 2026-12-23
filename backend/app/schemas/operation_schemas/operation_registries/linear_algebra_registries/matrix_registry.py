import numpy as np

from app.schemas.operation_schemas.operation_operands import (
    OperandGroupType,
    OperandGroupDefinition,
)
from app.schemas.operation_schemas.operation_definition import (
    OperationDomain,
    LinearAlgebraCategory,
    OperationDefinition,
)
from app.schemas.operation_schemas.operation_operands import OperandGroupConstraint
from app.schemas.operation_schemas.operation_registries.linear_algebra_registries.helper_functions import (
    _validate_scalar,
    _validate_matrix,
    _validate_square_matrix,
)


# ============================================================
# MATRIX OPERATIONS
# ============================================================

def matrix_add(
    A: np.ndarray,
    B: np.ndarray,
) -> np.ndarray:
    A = _validate_matrix(A, "First matrix")
    B = _validate_matrix(B, "Second matrix")

    if A.shape != B.shape:
        raise ValueError(
            "Both matrices must have the same dimensions. "
            f"Received shapes {A.shape} and {B.shape}."
        )

    return np.add(A, B)


def matrix_subtract(
    A: np.ndarray,
    B: np.ndarray,
) -> np.ndarray:
    A = _validate_matrix(A, "Minuend matrix")
    B = _validate_matrix(B, "Subtrahend matrix")

    if A.shape != B.shape:
        raise ValueError(
            "Both matrices must have the same dimensions. "
            f"Received shapes {A.shape} and {B.shape}."
        )

    return np.subtract(A, B)


def matrix_scalar_multiply(
    A: np.ndarray,
    scalar: float,
) -> np.ndarray:
    A = _validate_matrix(A)
    scalar = _validate_scalar(scalar)

    return np.multiply(A, scalar)


def matrix_multiply(
    A: np.ndarray,
    B: np.ndarray,
) -> np.ndarray:
    A = _validate_matrix(A, "Left matrix")
    B = _validate_matrix(B, "Right matrix")

    if A.shape[1] != B.shape[0]:
        raise ValueError(
            "The number of columns in the left matrix must equal "
            "the number of rows in the right matrix. "
            f"Received shapes {A.shape} and {B.shape}."
        )

    return np.matmul(A, B)


def determinant(
    A: np.ndarray,
) -> float:
    A = _validate_square_matrix(A)

    return np.linalg.det(A)


def matrix_trace(
    A: np.ndarray,
) -> float:
    A = _validate_square_matrix(A)

    return np.trace(A)


def matrix_inverse(
    A: np.ndarray,
) -> np.ndarray:
    A = _validate_square_matrix(A)

    if np.linalg.matrix_rank(A) < A.shape[0]:
        raise ValueError("Cannot invert a singular matrix.")

    try:
        return np.linalg.inv(A)
    except np.linalg.LinAlgError as exc:
        raise ValueError("Matrix inversion failed.") from exc


def matrix_rank(
    A: np.ndarray,
) -> int:
    A = _validate_matrix(A)

    return int(np.linalg.matrix_rank(A))


def matrix_norm_frobenius(
    A: np.ndarray,
) -> float:
    A = _validate_matrix(A)

    return float(np.linalg.norm(A, ord="fro"))





# ============================================================
# MATRIX OPERATION DEFINITIONS REGISTRY
# ============================================================

LINEAR_ALGEBRA_MATRIX_OPERATIONS: list[OperationDefinition] = [
    OperationDefinition(
        id="matrix_add",
        name="Matrix Addition",
        description="Adds two matrices element-wise to produce their sum.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.MATRIX,
        associated_function=matrix_add,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
            ),
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
            ),
        ],
    ),



    OperationDefinition(
        id="matrix_subtract",
        name="Matrix Subtraction",
        description="Subtracts the corresponding elements of the second matrix from the first matrix.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.MATRIX,
        associated_function=matrix_subtract,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
                label="Minuend Matrix",
            ),
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
                label="Subtrahend Matrix",
            ),
        ],
    ),



    OperationDefinition(
        id="matrix_scalar_multiply",
        name="Matrix Scalar Multiplication",
        description="Multiplies every element of a matrix by a scalar value.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.MATRIX,
        associated_function=matrix_scalar_multiply,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
            ),
            OperandGroupDefinition(
                type=OperandGroupType.SCALAR,
            ),
        ],
    ),



    OperationDefinition(
        id="matrix_multiply",
        name="Matrix Multiplication",
        description="Multiplies two matrices using the matrix multiplication operation.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.MATRIX,
        associated_function=matrix_multiply,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
                label="Left Matrix",
            ),
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
                label="Right Matrix",
            ),
        ],
    ),



    OperationDefinition(
        id="determinant",
        name="Determinant",
        description="Computes the determinant of a square matrix, providing a scalar value that characterizes certain properties of the matrix.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.MATRIX,
        associated_function=determinant,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
                constraints=[OperandGroupConstraint.SQUARE],
            ),
        ],
    ),



    OperationDefinition(
        id="matrix_trace",
        name="Matrix Trace",
        description="Computes the trace of a square matrix by summing its diagonal elements.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.MATRIX,
        associated_function=matrix_trace,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
                constraints=[OperandGroupConstraint.SQUARE],
            ),
        ],
    ),



    OperationDefinition(
        id="matrix_inverse",
        name="Matrix Inverse",
        description="Computes the inverse of a nonsingular square matrix, producing a matrix whose product with the original matrix is the identity matrix.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.MATRIX,
        associated_function=matrix_inverse,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
                constraints=[OperandGroupConstraint.SQUARE],
            ),
        ],
    ),



    OperationDefinition(
        id="matrix_rank",
        name="Matrix Rank",
        description="Determines the rank of a matrix, representing the maximum number of linearly independent rows or columns.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.MATRIX,
        associated_function=matrix_rank,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
            ),
        ],
    ),



    OperationDefinition(
        id="matrix_norm_frobenius",
        name="Matrix Norm (Frobenius)",
        description="Computes the Frobenius norm of a matrix by taking the square root of the sum of the squared absolute values of its elements.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.MATRIX,
        associated_function=matrix_norm_frobenius,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
            ),
        ],
    ),
]