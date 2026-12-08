import numpy as np

def _validate_scalar(
    scalar: float,
    name: str = "Scalar",
) -> float:
    if isinstance(scalar, (bool, np.bool_)) or not isinstance(
        scalar, (int, float, complex, np.number)
    ):
        raise TypeError(f"{name} must be a numeric scalar.")

    if not np.isfinite(scalar):
        raise ValueError(f"{name} must be finite.")

    return scalar

def _validate_vector(
    vector: np.ndarray,
    name: str = "Vector",
) -> np.ndarray:
    if not isinstance(vector, np.ndarray):
        raise TypeError(f"{name} must be a NumPy array.")

    if vector.ndim != 1:
        raise ValueError(f"{name} must be a one-dimensional array.")

    if vector.size == 0:
        raise ValueError(f"{name} cannot be empty.")

    if not np.issubdtype(vector.dtype, np.number):
        raise TypeError(f"{name} must contain numeric values.")

    if not np.all(np.isfinite(vector)):
        raise ValueError(f"{name} must contain only finite values.")

    return vector


def _validate_same_dimension(
    a: np.ndarray,
    b: np.ndarray,
) -> None:
    if a.shape != b.shape:
        raise ValueError(
            "Both vectors must have the same dimension. "
            f"Received dimensions {a.size} and {b.size}."
        )


def _validate_non_zero(
    vector: np.ndarray,
    name: str = "Vector",
) -> None:
    if np.linalg.norm(vector) == 0:
        raise ValueError(f"{name} cannot be the zero vector.")

def _validate_matrix(
    matrix: np.ndarray,
    name: str = "Matrix",
) -> np.ndarray:
    if not isinstance(matrix, np.ndarray):
        raise TypeError(f"{name} must be a NumPy array.")

    if matrix.ndim != 2:
        raise ValueError(f"{name} must be a two-dimensional array.")

    if 0 in matrix.shape:
        raise ValueError(f"{name} cannot have empty dimensions.")

    if not np.issubdtype(matrix.dtype, np.number):
        raise TypeError(f"{name} must contain numeric values.")

    if not np.all(np.isfinite(matrix)):
        raise ValueError(f"{name} must contain only finite values.")

    return matrix


def _validate_square_matrix(
    matrix: np.ndarray,
    name: str = "Matrix",
) -> np.ndarray:
    matrix = _validate_matrix(matrix, name)

    if matrix.shape[0] != matrix.shape[1]:
        raise ValueError(f"{name} must be square.")

    return matrix

def _validate_system_inputs(
    A: np.ndarray,
    b: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    A = _validate_matrix(A, "Coefficient matrix")
    b = _validate_vector(b, "Right-hand side vector")

    if A.shape[0] != b.size:
        raise ValueError(
            "The number of rows in the coefficient matrix must "
            "equal the dimension of the right-hand side vector. "
            f"Received matrix shape {A.shape} and vector dimension {b.size}."
        )

    return A, b


def _validate_nonsingular_matrix(
    matrix: np.ndarray,
    name: str = "Matrix",
) -> np.ndarray:
    matrix = _validate_square_matrix(matrix, name)

    if np.linalg.matrix_rank(matrix) < matrix.shape[0]:
        raise ValueError(f"{name} must be nonsingular.")

    return matrix


def _validate_tolerance(
    tolerance: float,
) -> float:
    if isinstance(tolerance, (bool, np.bool_)) or not isinstance(
        tolerance, (int, float, np.integer, np.floating)
    ):
        raise TypeError("Tolerance must be a real scalar.")

    if not np.isfinite(tolerance) or tolerance < 0:
        raise ValueError("Tolerance must be finite and nonnegative.")

    return float(tolerance)