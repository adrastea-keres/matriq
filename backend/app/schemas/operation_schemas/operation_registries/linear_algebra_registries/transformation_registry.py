import numpy as np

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
    _validate_scalar,
    _validate_vector,
    _validate_matrix,
    _validate_nonsingular_matrix,
    _validate_square_matrix,
)

# ============================================================
# TRANSFORMATION OPERATIONS
# ============================================================

def apply_linear_transformation(
    A: np.ndarray,
    x: np.ndarray,
) -> np.ndarray:
    A = _validate_matrix(A, "Transformation matrix")
    x = _validate_vector(x)

    if A.shape[1] != x.size:
        raise ValueError(
            "The number of columns in the transformation matrix "
            "must equal the vector dimension."
        )

    return A @ x


def compose_transformations(
    A: np.ndarray,
    B: np.ndarray,
) -> np.ndarray:
    A = _validate_matrix(A, "First transformation matrix")
    B = _validate_matrix(B, "Second transformation matrix")

    if A.shape[0] != B.shape[1]:
        raise ValueError(
            "The number of rows in the first transformation matrix "
            "must equal the number of columns in the second transformation matrix."
        )

    return B @ A


def identity_transformation(
    x: np.ndarray,
) -> np.ndarray:
    x = _validate_vector(x)

    return x.copy()


def rotation_transformation(
    x: np.ndarray,
    theta: float,
    axis: np.ndarray | None = None,
) -> np.ndarray:
    x = _validate_vector(x)
    theta = _validate_scalar(theta, "Rotation angle")

    if np.iscomplexobj(theta):
        raise ValueError("Rotation angle must be real-valued.")

    if np.iscomplexobj(x):
        raise ValueError("Rotation requires a real-valued vector.")

    if x.size == 2:
        if axis is not None:
            raise ValueError(
                "A rotation axis is not applicable to 2D rotation."
            )

        R = np.array([
            [np.cos(theta), -np.sin(theta)],
            [np.sin(theta), np.cos(theta)],
        ])

    elif x.size == 3:
        if axis is None:
            raise ValueError(
                "A rotation axis is required for 3D rotation."
            )

        axis = _validate_vector(axis, "Rotation axis")

        if axis.size != 3:
            raise ValueError(
                "The rotation axis must have exactly three components."
            )

        if np.iscomplexobj(axis):
            raise ValueError("Rotation axis must be real-valued.")

        magnitude = np.linalg.norm(axis)

        if magnitude == 0:
            raise ValueError("Rotation axis cannot be the zero vector.")

        axis = axis / magnitude

        K = np.array([
            [0, -axis[2], axis[1]],
            [axis[2], 0, -axis[0]],
            [-axis[1], axis[0], 0],
        ])

        R = (
            np.eye(3)
            + np.sin(theta) * K
            + (1 - np.cos(theta)) * (K @ K)
        )

    else:
        raise ValueError(
            "Rotation supports only two-dimensional and "
            "three-dimensional vectors."
        )

    return R @ x


def reflection_transformation(
    A: np.ndarray,
    x: np.ndarray,
) -> np.ndarray:
    A = _validate_square_matrix(A, "Reflection matrix")
    x = _validate_vector(x)

    if A.shape[1] != x.size:
        raise ValueError(
            "The reflection matrix dimensions must match the vector dimension."
        )

    if not np.allclose(A, A.conj().T):
        raise ValueError(
            "Reflection matrix must be symmetric or Hermitian."
        )

    if not np.allclose(A.conj().T @ A, np.eye(A.shape[0])):
        raise ValueError(
            "Reflection matrix must be orthogonal or unitary."
        )

    if not np.allclose(A @ A, np.eye(A.shape[0])):
        raise ValueError(
            "Reflection matrix must be involutory (A squared must equal identity)."
        )

    return A @ x


def scaling_transformation(
    scales: np.ndarray,
    x: np.ndarray,
) -> np.ndarray:
    scales = _validate_vector(scales, "Scaling factors")
    x = _validate_vector(x)

    if scales.size != x.size:
        raise ValueError(
            "The number of scaling factors must equal the vector dimension."
        )

    return scales * x


def shear_transformation(
    A: np.ndarray,
    x: np.ndarray,
) -> np.ndarray:
    A = _validate_square_matrix(A, "Shear matrix")
    x = _validate_vector(x)

    if A.shape[0] != x.size:
        raise ValueError(
            "The shear matrix dimensions must match the vector dimension."
        )

    if not np.allclose(np.diag(A), 1):
        raise ValueError(
            "A shear matrix must have ones along its main diagonal."
        )

    return A @ x


def projection_transformation(
    A: np.ndarray,
    x: np.ndarray,
) -> np.ndarray:
    A = _validate_matrix(A, "Basis matrix")
    x = _validate_vector(x)

    if A.shape[0] != x.size:
        raise ValueError(
            "The vector dimension must equal the number of rows "
            "in the basis matrix."
        )

    return A @ (np.linalg.pinv(A) @ x)


def change_of_basis(
    P: np.ndarray,
    Q: np.ndarray,
    x: np.ndarray,
) -> np.ndarray:
    P = _validate_nonsingular_matrix(P, "Source basis matrix")
    Q = _validate_nonsingular_matrix(Q, "Target basis matrix")
    x = _validate_vector(x)

    if P.shape != Q.shape:
        raise ValueError(
            "Source and target basis matrices must have identical dimensions."
        )

    if x.size != P.shape[1]:
        raise ValueError(
            "The coordinate vector dimension must equal the basis dimension."
        )

    return np.linalg.solve(Q, P @ x)


def transformation_matrix(
    vectors: np.ndarray,
) -> np.ndarray:
    vectors = _validate_matrix(
        vectors,
        "Transformed basis vectors",
    )

    return vectors.T









# ============================================================
# TRANSFORMATION OPERATION DEFINITIONS REGISTRY
# ============================================================

LINEAR_ALGEBRA_TRANSFORMATION_OPERATIONS: list[OperationDefinition] = [
    OperationDefinition(
        id="apply_linear_transformation",
        name="Apply Linear Transformation",
        description="Applies a linear transformation represented by a matrix to a vector, mapping it from the transformation's input space into its output space.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.TRANSFORMATION,
        associated_function=apply_linear_transformation,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
                label="Transformation Matrix",
            ),
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
            ),
        ],
    ),



    OperationDefinition(
        id="compose_transformations",
        name="Compose Transformations",
        description="Applies the first transformation and then the second, producing a single matrix that represents both transformations. The first matrix maps into the second matrix's input space.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.TRANSFORMATION,
        associated_function=compose_transformations,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
                label="First Transformation Matrix (applied first)",
            ),
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
                label="Second Transformation Matrix (applied second)",
            ),
        ],
    ),



    OperationDefinition(
        id="identity_transformation",
        name="Identity Transformation",
        description="Applies the identity transformation to a vector, preserving its components, magnitude, and direction.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.TRANSFORMATION,
        associated_function=identity_transformation,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
            ),
        ],
    ),



    OperationDefinition(
        id="rotation_transformation",
        name="Rotation Transformation",
        description="Rotates a two-dimensional or three-dimensional vector by an angle in radians. Three-dimensional rotations are performed around a specified axis.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.TRANSFORMATION,
        associated_function=rotation_transformation,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
                label="Vector to Rotate",
            ),
            OperandGroupDefinition(
                type=OperandGroupType.SCALAR,
                label="Rotation Angle",
            ),
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
                label="Rotation Axis (3D only)",
                operand_min=0,
                operand_max=1,
            ),
        ],
    ),



    OperationDefinition(
        id="reflection_transformation",
        name="Reflection Transformation",
        description="Reflects a vector across a subspace or hyperplane using a symmetric orthogonal reflection matrix.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.TRANSFORMATION,
        associated_function=reflection_transformation,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
                label="Reflection Matrix",
                constraints=[OperandGroupConstraint.SQUARE],
            ),
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
                label="Vector to Reflect",
            ),
        ],
    ),



    OperationDefinition(
        id="scaling_transformation",
        name="Scaling Transformation",
        description="Scales a vector independently along its coordinate axes using the supplied scaling factors.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.TRANSFORMATION,
        associated_function=scaling_transformation,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
                label="Scaling Factors",
            ),
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
                label="Vector to Scale",
            ),
        ],
    ),



    OperationDefinition(
        id="shear_transformation",
        name="Shear Transformation",
        description="Applies a shear transformation that displaces coordinates along specified directions while preserving the matrix's diagonal scaling factors.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.TRANSFORMATION,
        associated_function=shear_transformation,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
                label="Shear Matrix",
                constraints=[OperandGroupConstraint.SQUARE],
            ),
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
                label="Vector to Transform",
            ),
        ],
    ),



    OperationDefinition(
        id="projection_transformation",
        name="Projection Transformation",
        description="Computes the orthogonal projection of a vector onto the column space spanned by the columns of a supplied basis matrix.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.TRANSFORMATION,
        associated_function=projection_transformation,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
                label="Basis Matrix",
            ),
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
                label="Vector to Project",
            ),
        ],
    ),



    OperationDefinition(
        id="change_of_basis",
        name="Change of Basis",
        description="Converts the coordinate representation of a vector from a source basis to a target basis, preserving the underlying geometric vector.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.TRANSFORMATION,
        associated_function=change_of_basis,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
                label="Source Basis Matrix",
                constraints=[OperandGroupConstraint.SQUARE],
            ),
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
                label="Target Basis Matrix",
                constraints=[OperandGroupConstraint.SQUARE],
            ),
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
                label="Source Coordinates",
            ),
        ],
    ),



    OperationDefinition(
        id="transformation_matrix",
        name="Transformation Matrix",
        description="Constructs the matrix representation of a linear transformation from the images of the standard basis vectors, supplied as rows of a matrix.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.TRANSFORMATION,
        associated_function=transformation_matrix,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.MATRIX,
                label="Transformed Basis Vectors",
            ),
        ],
    ),
]