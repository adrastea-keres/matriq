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
    _validate_vector,
    _validate_matrix,
    _validate_nonsingular_matrix,
    _validate_system_inputs,
    _validate_tolerance,
)


# ============================================================
# LINEAR SYSTEM OPERATIONS
# ============================================================

def solve_linear_system(
    A: np.ndarray,
    b: np.ndarray,
) -> np.ndarray:
    A, b = _validate_system_inputs(A, b)
    A = _validate_nonsingular_matrix(A, "Coefficient matrix")

    return np.linalg.solve(A, b)


def gaussian_elimination(
    A: np.ndarray,
    b: np.ndarray,
    tolerance: float = 1e-12,
) -> np.ndarray:
    A, b = _validate_system_inputs(A, b)
    tolerance = _validate_tolerance(tolerance)

    augmented = np.column_stack((A, b)).astype(
        np.result_type(A.dtype, b.dtype, np.float64),
        copy=False,
    )

    rows, cols = A.shape
    pivot_row = 0

    for col in range(cols):
        if pivot_row >= rows:
            break

        pivot = pivot_row + np.argmax(
            np.abs(augmented[pivot_row:, col])
        )

        if np.abs(augmented[pivot, col]) <= tolerance:
            continue

        augmented[[pivot_row, pivot]] = augmented[
            [pivot, pivot_row]
        ]

        for row in range(pivot_row + 1, rows):
            factor = augmented[row, col] / augmented[pivot_row, col]
            augmented[row] -= factor * augmented[pivot_row]

        pivot_row += 1

    return augmented


def gauss_jordan_elimination(
    A: np.ndarray,
    tolerance: float = 1e-12,
) -> np.ndarray:
    A = _validate_matrix(A)
    tolerance = _validate_tolerance(tolerance)

    matrix = A.astype(
        np.result_type(A.dtype, np.float64),
        copy=True,
    )

    rows, cols = matrix.shape
    pivot_row = 0

    for col in range(cols):
        if pivot_row >= rows:
            break

        pivot = pivot_row + np.argmax(
            np.abs(matrix[pivot_row:, col])
        )

        if np.abs(matrix[pivot, col]) <= tolerance:
            continue

        matrix[[pivot_row, pivot]] = matrix[
            [pivot, pivot_row]
        ]

        matrix[pivot_row] /= matrix[pivot_row, col]

        for row in range(rows):
            if row == pivot_row:
                continue

            matrix[row] -= matrix[row, col] * matrix[pivot_row]

        matrix[np.abs(matrix) <= tolerance] = 0

        pivot_row += 1

    return matrix


def system_consistency(
    A: np.ndarray,
    b: np.ndarray,
) -> bool:
    A, b = _validate_system_inputs(A, b)

    augmented = np.column_stack((A, b))

    return bool(
        np.linalg.matrix_rank(A)
        == np.linalg.matrix_rank(augmented)
    )


def system_solution_count(
    A: np.ndarray,
    b: np.ndarray,
) -> int | float:
    A, b = _validate_system_inputs(A, b)

    rank_A = np.linalg.matrix_rank(A)
    rank_augmented = np.linalg.matrix_rank(
        np.column_stack((A, b))
    )

    if rank_A != rank_augmented:
        return 0

    if rank_A == A.shape[1]:
        return 1

    return np.inf


def back_substitution(
    U: np.ndarray,
    b: np.ndarray,
) -> np.ndarray:
    U, b = _validate_system_inputs(U, b)
    U = _validate_square_matrix(U, "Upper triangular matrix")

    if not np.allclose(U, np.triu(U)):
        raise ValueError(
            "The coefficient matrix must be upper triangular."
        )

    if np.any(np.isclose(np.diag(U), 0)):
        raise ValueError(
            "The upper triangular matrix must have nonzero diagonal entries."
        )

    return linalg.solve_triangular(U, b, lower=False)


def forward_substitution(
    L: np.ndarray,
    b: np.ndarray,
) -> np.ndarray:
    L, b = _validate_system_inputs(L, b)
    L = _validate_square_matrix(L, "Lower triangular matrix")

    if not np.allclose(L, np.tril(L)):
        raise ValueError(
            "The coefficient matrix must be lower triangular."
        )

    if np.any(np.isclose(np.diag(L), 0)):
        raise ValueError(
            "The lower triangular matrix must have nonzero diagonal entries."
        )

    return linalg.solve_triangular(L, b, lower=True)


def lu_solve(
    A: np.ndarray,
    b: np.ndarray,
) -> np.ndarray:
    A, b = _validate_system_inputs(A, b)
    A = _validate_nonsingular_matrix(A, "Coefficient matrix")

    lu, piv = linalg.lu_factor(A)

    return linalg.lu_solve((lu, piv), b)


# ============================================================
# MATRIX SUBSPACE OPERATIONS
# ============================================================

def vector_in_matrix_column_space(
    A: np.ndarray,
    x: np.ndarray,
    tolerance: float = 1e-10,
) -> bool:
    A = _validate_matrix(A, "Subspace-defining matrix")
    x = _validate_vector(x, "Vector to test")
    tolerance = _validate_tolerance(tolerance)

    if x.size != A.shape[0]:
        raise ValueError(
            "The vector dimension must equal the number of rows "
            "in the matrix for column-space membership."
        )

    solution, _, _, _ = np.linalg.lstsq(A, x, rcond=None)

    residual = A @ solution - x

    return bool(np.linalg.norm(residual) <= tolerance)


def vector_in_matrix_row_space(
    A: np.ndarray,
    x: np.ndarray,
    tolerance: float = 1e-10,
) -> bool:
    A = _validate_matrix(A, "Subspace-defining matrix")
    x = _validate_vector(x, "Vector to test")
    tolerance = _validate_tolerance(tolerance)

    if x.size != A.shape[1]:
        raise ValueError(
            "The vector dimension must equal the number of columns "
            "in the matrix for row-space membership."
        )

    projection = np.linalg.pinv(A) @ A @ x

    return bool(
        np.linalg.norm(projection - x) <= tolerance
    )


def vector_orthogonal_to_matrix_space(
    A: np.ndarray,
    x: np.ndarray,
    tolerance: float = 1e-10,
) -> bool:
    A = _validate_matrix(A, "Subspace-defining matrix")
    x = _validate_vector(x, "Vector to test")
    tolerance = _validate_tolerance(tolerance)

    if x.size != A.shape[0]:
        raise ValueError(
            "The vector dimension must equal the number of rows "
            "in the matrix for orthogonality to its column space."
        )

    projection = A @ (np.linalg.pinv(A) @ x)

    return bool(
        np.linalg.norm(projection) <= tolerance
    )







# ============================================================
# LINEAR SYSTEM OPERATION DEFINITIONS REGISTRY
# ============================================================

LINEAR_ALGEBRA_LINEAR_SYSTEM_OPERATIONS: list[OperationDefinition] = [
    OperationDefinition(
        id="solve_linear_system",
        name="Solve Linear System",
        description="Solves a square, nonsingular system of linear equations Ax = b for the unknown vector x.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.LINEAR_SYSTEM,
        associated_function=solve_linear_system,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
                label="Coefficient Matrix",
                constraints=[OperandGroupConstraint.SQUARE],
            ),
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
                label="Right-Hand Side",
            ),
        ],
    ),



    OperationDefinition(
        id="gaussian_elimination",
        name="Gaussian Elimination",
        description="Performs forward elimination on an augmented linear system to obtain a row-echelon matrix.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.LINEAR_SYSTEM,
        associated_function=gaussian_elimination,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
                label="Coefficient Matrix",
            ),
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
                label="Right-Hand Side",
            ),
        ],
    ),



    OperationDefinition(
        id="gauss_jordan_elimination",
        name="Gauss-Jordan Elimination",
        description="Performs forward and backward elimination on a matrix to obtain reduced row-echelon form.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.LINEAR_SYSTEM,
        associated_function=gauss_jordan_elimination,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
            ),
        ],
    ),



    OperationDefinition(
        id="system_consistency",
        name="System Consistency",
        description="Determines whether a system of linear equations has at least one solution by comparing the ranks of its coefficient and augmented matrices.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.LINEAR_SYSTEM,
        associated_function=system_consistency,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
                label="Coefficient Matrix",
            ),
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
                label="Right-Hand Side",
            ),
        ],
    ),



    OperationDefinition(
        id="system_solution_count",
        name="System Solution Count",
        description="Determines whether a linear system has zero, one, or infinitely many solutions based on the ranks of its coefficient and augmented matrices.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.LINEAR_SYSTEM,
        associated_function=system_solution_count,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
                label="Coefficient Matrix",
            ),
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
                label="Right-Hand Side",
            ),
        ],
    ),



    OperationDefinition(
        id="back_substitution",
        name="Back Substitution",
        description="Solves an upper triangular linear system using backward substitution.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.LINEAR_SYSTEM,
        associated_function=back_substitution,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
                label="Upper Triangular Matrix",
                constraints=[OperandGroupConstraint.SQUARE],
            ),
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
                label="Right-Hand Side",
            ),
        ],
    ),



    OperationDefinition(
        id="forward_substitution",
        name="Forward Substitution",
        description="Solves a lower triangular linear system using forward substitution.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.LINEAR_SYSTEM,
        associated_function=forward_substitution,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
                label="Lower Triangular Matrix",
                constraints=[OperandGroupConstraint.SQUARE],
            ),
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
                label="Right-Hand Side",
            ),
        ],
    ),



    OperationDefinition(
        id="lu_solve",
        name="LU Solve",
        description="Solves a square, nonsingular system of linear equations using LU factorization.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.LINEAR_SYSTEM,
        associated_function=lu_solve,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
                label="Coefficient Matrix",
                constraints=[OperandGroupConstraint.SQUARE],
            ),
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
                label="Right-Hand Side",
            ),
        ],
    ),



    OperationDefinition(
        id="vector_in_matrix_column_space",
        name="Vector in Matrix Column Space",
        description="Determines whether a vector belongs to the column space of a matrix.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.LINEAR_SYSTEM,
        associated_function=vector_in_matrix_column_space,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
                label="Subspace-Defining Matrix",
            ),
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
                label="Vector to Test",
            ),
        ],
    ),



    OperationDefinition(
        id="vector_in_matrix_row_space",
        name="Vector in Matrix Row Space",
        description="Determines whether a vector belongs to the row space of a matrix.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.LINEAR_SYSTEM,
        associated_function=vector_in_matrix_row_space,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
                label="Subspace-Defining Matrix",
            ),
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
                label="Vector to Test",
            ),
        ],
    ),



    OperationDefinition(
        id="vector_orthogonal_to_matrix_space",
        name="Vector Orthogonal to Matrix Space",
        description="Determines whether a vector is orthogonal to the column space of a matrix.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.LINEAR_SYSTEM,
        associated_function=vector_orthogonal_to_matrix_space,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
                label="Subspace-Defining Matrix",
            ),
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
                label="Vector to Test",
            ),
        ],
    ),
]