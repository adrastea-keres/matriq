import numpy as np
from scipy import linalg

from app.schemas.operation_schemas.operation_operands import (
    OperandGroupType,
    OperandGroupDefinition,
    OperandGroupConstraint,
)
from app.schemas.operation_schemas.operation_definition import (
    OperationDomain,
    LinearAlgebraCategory,
    OperationDefinition,
)
from app.schemas.operation_schemas.operation_registries.linear_algebra_registries.helper_functions import (
    _validate_matrix,
    _validate_square_matrix,
)

# ============================================================
# DECOMPOSITION OPERATIONS
# ============================================================

def lu_decomposition(
    A: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    A = _validate_matrix(A)

    P, L, U = linalg.lu(A)

    return P, L, U


def qr_decomposition(
    A: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    A = _validate_matrix(A)

    Q, R = np.linalg.qr(A, mode="reduced")

    return Q, R


def cholesky_decomposition(
    A: np.ndarray,
) -> np.ndarray:
    A = _validate_square_matrix(A)

    if not np.allclose(A, A.conj().T, rtol=1e-10, atol=1e-12):
        raise ValueError(
            "Matrix must be symmetric (or Hermitian for complex matrices)."
        )

    try:
        return np.linalg.cholesky(A)
    except np.linalg.LinAlgError as exc:
        raise ValueError(
            "Matrix must be positive-definite to perform Cholesky decomposition."
        ) from exc


def singular_value_decomposition(
    A: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    A = _validate_matrix(A)

    U, S, Vh = np.linalg.svd(A, full_matrices=True)

    return U, S, Vh


def eigenvalues(
    A: np.ndarray,
) -> np.ndarray:
    A = _validate_square_matrix(A)

    return np.linalg.eigvals(A)


def eigenvectors(
    A: np.ndarray,
) -> np.ndarray:
    A = _validate_square_matrix(A)

    _, V = np.linalg.eig(A)

    return V


def eigen_decomposition(
    A: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    A = _validate_square_matrix(A)

    eigenvalues, eigenvectors = np.linalg.eig(A)

    if np.linalg.matrix_rank(eigenvectors) < A.shape[0]:
        raise ValueError(
            "Matrix is not diagonalizable because its eigenvectors "
            "do not form a linearly independent basis."
        )

    diagonal = np.diag(eigenvalues)

    return eigenvectors, diagonal


def polar_decomposition(
    A: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    A = _validate_matrix(A)

    U, P = linalg.polar(A)

    return U, P


def schur_decomposition(
    A: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    A = _validate_square_matrix(A)

    T, Z = linalg.schur(A, output="complex")

    return Z, T









# ============================================================
# DECOMPOSITION OPERATION DEFINITIONS REGISTRY
# ============================================================

LINEAR_ALGEBRA_DECOMPOSITION_OPERATIONS: list[OperationDefinition] = [
    OperationDefinition(
        id="lu_decomposition",
        name="LU Decomposition",
        description="Factors a matrix into a permutation matrix, a lower triangular matrix, and an upper triangular matrix such that A = PLU.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.DECOMPOSITION,
        associated_function=lu_decomposition,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
            ),
        ],
    ),



    OperationDefinition(
        id="qr_decomposition",
        name="QR Decomposition",
        description="Factors a matrix into a matrix with orthonormal columns and an upper triangular or trapezoidal matrix using reduced QR decomposition.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.DECOMPOSITION,
        associated_function=qr_decomposition,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
            ),
        ],
    ),



    OperationDefinition(
        id="cholesky_decomposition",
        name="Cholesky Decomposition",
        description="Factors a symmetric positive-definite or Hermitian positive-definite matrix into a lower triangular matrix and its conjugate transpose.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.DECOMPOSITION,
        associated_function=cholesky_decomposition,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
                constraints=[OperandGroupConstraint.SQUARE],
            ),
        ],
    ),



    OperationDefinition(
        id="svd",
        name="Singular Value Decomposition",
        description="Decomposes a matrix into two orthogonal or unitary matrices and a vector of singular values.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.DECOMPOSITION,
        associated_function=singular_value_decomposition,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
            ),
        ],
    ),



    OperationDefinition(
        id="eigenvalues",
        name="Eigenvalues",
        description="Computes the eigenvalues of a square matrix.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.DECOMPOSITION,
        associated_function=eigenvalues,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
                constraints=[OperandGroupConstraint.SQUARE],
            ),
        ],
    ),



    OperationDefinition(
        id="eigenvectors",
        name="Eigenvectors",
        description="Computes a set of eigenvectors of a square matrix, with each eigenvector represented as a column of the resulting matrix.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.DECOMPOSITION,
        associated_function=eigenvectors,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
                constraints=[OperandGroupConstraint.SQUARE],
            ),
        ],
    ),



    OperationDefinition(
        id="eigen_decomposition",
        name="Eigen Decomposition",
        description="Decomposes a diagonalizable square matrix into a matrix of linearly independent eigenvectors and a diagonal matrix of corresponding eigenvalues.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.DECOMPOSITION,
        associated_function=eigen_decomposition,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
                constraints=[OperandGroupConstraint.SQUARE],
            ),
        ],
    ),



    OperationDefinition(
        id="polar_decomposition",
        name="Polar Decomposition",
        description="Factors a matrix into a unitary or partial isometry factor and a positive-semidefinite factor.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.DECOMPOSITION,
        associated_function=polar_decomposition,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
            ),
        ],
    ),



    OperationDefinition(
        id="schur_decomposition",
        name="Schur Decomposition",
        description="Decomposes a square matrix into a unitary matrix and an upper triangular Schur form such that A = ZTZᴴ.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.DECOMPOSITION,
        associated_function=schur_decomposition,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
                constraints=[OperandGroupConstraint.SQUARE],
            ),
        ],
    ),
]