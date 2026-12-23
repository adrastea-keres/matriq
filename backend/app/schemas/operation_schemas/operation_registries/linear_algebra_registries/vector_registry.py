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
    _validate_vector,
    _validate_same_dimension,
    _validate_non_zero,
)

# ============================================================
# VECTOR OPERATIONS
# ============================================================

def vector_add(
    a: np.ndarray,
    b: np.ndarray,
) -> np.ndarray:
    a = _validate_vector(a, "First vector")
    b = _validate_vector(b, "Second vector")

    _validate_same_dimension(a, b)

    return np.add(a, b)


def vector_subtract(
    a: np.ndarray,
    b: np.ndarray,
) -> np.ndarray:
    a = _validate_vector(a, "First vector")
    b = _validate_vector(b, "Second vector")

    _validate_same_dimension(a, b)

    return np.subtract(a, b)


def scalar_multiply(
    vector: np.ndarray,
    scalar: float,
) -> np.ndarray:
    vector = _validate_vector(vector)
    scalar = _validate_scalar(scalar)

    return np.multiply(vector, scalar)


def vector_magnitude(
    vector: np.ndarray,
) -> float:
    vector = _validate_vector(vector)

    return float(np.linalg.norm(vector))


def vector_normalize(
    vector: np.ndarray,
) -> np.ndarray:
    vector = _validate_vector(vector)

    magnitude = np.linalg.norm(vector)

    if magnitude == 0:
        raise ValueError("Cannot normalize a zero vector.")

    return vector / magnitude


def dot_product(
    a: np.ndarray,
    b: np.ndarray,
) -> float:
    a = _validate_vector(a, "First vector")
    b = _validate_vector(b, "Second vector")

    _validate_same_dimension(a, b)

    return float(np.dot(a, b))


def cross_product(
    a: np.ndarray,
    b: np.ndarray,
) -> np.ndarray:
    a = _validate_vector(a, "First vector")
    b = _validate_vector(b, "Second vector")

    if a.size != 3 or b.size != 3:
        raise ValueError(
            "Cross product requires two three-dimensional vectors."
        )

    return np.cross(a, b)


def vector_angle(
    a: np.ndarray,
    b: np.ndarray,
) -> float:
    a = _validate_vector(a, "First vector")
    b = _validate_vector(b, "Second vector")

    _validate_same_dimension(a, b)
    _validate_non_zero(a, "First vector")
    _validate_non_zero(b, "Second vector")

    cosine = np.dot(a, b) / (
        np.linalg.norm(a) * np.linalg.norm(b)
    )

    return float(np.arccos(np.clip(cosine, -1.0, 1.0)))


def vector_projection(
    a: np.ndarray,
    b: np.ndarray,
) -> np.ndarray:
    a = _validate_vector(a, "Vector to project")
    b = _validate_vector(b, "Projection direction")

    _validate_same_dimension(a, b)
    _validate_non_zero(b, "Projection direction")

    return (np.dot(a, b) / np.dot(b, b)) * b


def vector_distance(
    a: np.ndarray,
    b: np.ndarray,
) -> float:
    a = _validate_vector(a, "First vector")
    b = _validate_vector(b, "Second vector")

    _validate_same_dimension(a, b)

    return float(np.linalg.norm(a - b))




# ============================================================
# VECTOR OPERATION DEFINTIIONS REGISTRY
# ============================================================

LINEAR_ALGEBRA_VECTOR_OPERATIONS: list[OperationDefinition] = [
    OperationDefinition(
        id="vector_add",
        name="Vector Addition",
        description="Adds two vectors component-wise to produce their sum.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.VECTOR,
        associated_function=vector_add,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
                label="First Vector",
            ),
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
                label="Second Vector",
            ),
        ],
    ),



    OperationDefinition(
        id="vector_subtract",
        name="Vector Subtraction",
        description="Subtracts the components of the second vector from the first vector.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.VECTOR,
        associated_function=vector_subtract,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
                label="First Vector",
            ),
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
                label="Second Vector",
            ),
        ],
    ),



    OperationDefinition(
        id="scalar_multiply",
        name="Scalar Multiplication",
        description="Multiplies every component of a vector by a scalar value.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.VECTOR,
        associated_function=scalar_multiply,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
            ),
            OperandGroupDefinition(
                type=OperandGroupType.SCALAR,
            ),
        ],
    ),



    OperationDefinition(
        id="vector_magnitude",
        name="Vector Magnitude",
        description="Computes the Euclidean magnitude or length of a vector.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.VECTOR,
        associated_function=vector_magnitude,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
            ),
        ],
    ),



    OperationDefinition(
        id="vector_normalize",
        name="Vector Normalization",
        description="Normalizes a vector by scaling it to unit length while preserving its direction.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.VECTOR,
        associated_function=vector_normalize,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
                constraints=[OperandGroupConstraint.NON_ZERO],
            ),
        ],
    ),



    OperationDefinition(
        id="dot_product",
        name="Dot Product",
        description="Computes the dot product of two vectors by multiplying corresponding components and summing the results.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.VECTOR,
        associated_function=dot_product,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
                label="First Vector",
            ),
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
                label="Second Vector",
            ),
        ],
    ),



    OperationDefinition(
        id="cross_product",
        name="Cross Product",
        description="Computes the cross product of two three-dimensional vectors, producing a vector perpendicular to both input vectors.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.VECTOR,
        associated_function=cross_product,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
                label="First Vector",
            ),
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
                label="Second Vector",
            ),
        ],
    ),



    OperationDefinition(
        id="vector_angle",
        name="Vector Angle",
        description="Computes the angle between two non-zero vectors using their dot product and magnitudes.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.VECTOR,
        associated_function=vector_angle,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
                label="First Vector",
                constraints=[OperandGroupConstraint.NON_ZERO],
            ),
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
                label="Second Vector",
                constraints=[OperandGroupConstraint.NON_ZERO],
            ),
        ],
    ),



    OperationDefinition(
        id="vector_projection",
        name="Vector Projection",
        description="Projects one vector onto another, producing the component of the first vector in the direction of the second vector.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.VECTOR,
        associated_function=vector_projection,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
                label="Vector to Project",
            ),
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
                label="Projection Direction",
                constraints=[OperandGroupConstraint.NON_ZERO],
            ),
        ],
    ),



    OperationDefinition(
        id="vector_distance",
        name="Vector Distance",
        description="Computes the Euclidean distance between two vectors by calculating the magnitude of their difference.",

        domain=OperationDomain.LINEAR_ALGEBRA,
        category=LinearAlgebraCategory.VECTOR,
        associated_function=vector_distance,

        operands=[
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
                label="First Vector",
            ),
            OperandGroupDefinition(
                type=OperandGroupType.VECTOR,
                label="Second Vector",
            ),
        ],
    ),
]