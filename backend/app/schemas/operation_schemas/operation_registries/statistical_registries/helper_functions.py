import numpy as np
from app.schemas.operation_schemas.operation_registries.linear_algebra_registries.helper_functions import (
    _validate_scalar,
)


def _validate_numerical_variable(
    variable: np.ndarray,
    name: str = "Numerical variable",
) -> np.ndarray:
    variable = np.asarray(variable)

    if variable.ndim != 1:
        raise ValueError(f"{name} must be a one-dimensional array.")

    if variable.size == 0:
        raise ValueError(f"{name} cannot be empty.")

    if (
        not np.issubdtype(variable.dtype, np.number)
        or np.issubdtype(variable.dtype, np.bool_)
        or np.issubdtype(variable.dtype, np.complexfloating)
    ):
        raise TypeError(f"{name} must contain real numerical values.")

    if np.any(np.isinf(variable)):
        raise ValueError(f"{name} cannot contain infinite values.")

    # Ignore missing numerical observations.
    variable = variable[~np.isnan(variable)]

    if variable.size == 0:
        raise ValueError(
            f"{name} must contain at least one non-missing observation."
        )

    return variable


def _validate_variable(
    variable: np.ndarray,
    name: str = "Variable",
) -> np.ndarray:
    variable = np.asarray(variable)

    if variable.ndim != 1:
        raise ValueError(f"{name} must be a one-dimensional array.")

    if variable.size == 0:
        raise ValueError(f"{name} cannot be empty.")

    return variable


def _validate_real_statistical_scalar(
    scalar: float,
    name: str = "Scalar",
) -> float:
    scalar = _validate_scalar(scalar, name)

    if np.iscomplexobj(scalar):
        raise TypeError(f"{name} must be real-valued.")

    return float(scalar)

def _validate_confidence_level(confidence: float) -> float:
    confidence = _validate_real_statistical_scalar(
        confidence,
        "Confidence level",
    )

    if not 0 < confidence < 1:
        raise ValueError(
            "Confidence level must be strictly between 0 and 1."
        )

    return confidence


def _validate_sample_size(
    sample_size: float,
    name: str = "Sample size",
) -> int:
    sample_size = _validate_real_statistical_scalar(
        sample_size,
        name,
    )

    if not sample_size.is_integer():
        raise ValueError(f"{name} must be an integer.")

    sample_size = int(sample_size)

    if sample_size < 1:
        raise ValueError(f"{name} must be positive.")

    return sample_size

def _validate_nonnegative_integer(
    value: float,
    name: str,
) -> int:
    value = _validate_real_statistical_scalar(value, name)

    if not value.is_integer() or value < 0:
        raise ValueError(
            f"{name} must be a non-negative integer."
        )

    return int(value)


def _validate_degrees_of_freedom(
    degrees_of_freedom: float,
) -> float:
    degrees_of_freedom = _validate_real_statistical_scalar(
        degrees_of_freedom,
        "Degrees of freedom",
    )

    if degrees_of_freedom <= 0:
        raise ValueError(
            "Degrees of freedom must be positive."
        )

    return degrees_of_freedom


def _validate_paired_numerical_variables(
    a: np.ndarray,
    b: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    a = _validate_numerical_variable(a, "First variable")
    b = _validate_numerical_variable(b, "Second variable")

    if a.size != b.size:
        raise ValueError(
            "Both variables must contain the same number of "
            "non-missing observations."
        )

    return a, b

def _validate_multivariate_data(
    data: np.ndarray,
    min_features: int = 1,
    min_observations: int = 2,
) -> np.ndarray:
    data = np.asarray(data)

    if data.ndim != 2:
        raise ValueError(
            "Data must be a two-dimensional array, "
            "with observations as rows and variables as columns."
        )

    if not np.issubdtype(data.dtype, np.number):
        raise TypeError("All variables must contain numerical data.")

    if np.issubdtype(data.dtype, np.complexfloating):
        raise TypeError("Complex-valued data is not supported.")

    data = data.astype(float, copy=False)

    if not np.all(np.isfinite(data)):
        raise ValueError(
            "Data must not contain NaN or infinite values."
        )

    observations, features = data.shape

    if observations < min_observations:
        raise ValueError(
            f"At least {min_observations} observations are required."
        )

    if features < min_features:
        raise ValueError(
            f"At least {min_features} numerical variables are required."
        )

    return data

def _validate_correlation_variable(
    variable: np.ndarray,
    name: str = "Variable",
    min_observations: int = 2,
) -> np.ndarray:
    variable = np.asarray(variable)

    if variable.ndim != 1:
        raise ValueError(
            f"{name} must be a one-dimensional array."
        )

    if not np.issubdtype(variable.dtype, np.number):
        raise TypeError(
            f"{name} must contain numerical values."
        )

    if np.issubdtype(variable.dtype, np.complexfloating):
        raise TypeError(
            f"{name} must contain real-valued numbers."
        )

    variable = variable.astype(float, copy=False)

    if not np.all(np.isfinite(variable)):
        raise ValueError(
            f"{name} must not contain NaN or infinite values."
        )

    if variable.size < min_observations:
        raise ValueError(
            f"{name} must contain at least "
            f"{min_observations} observations."
        )

    return variable


def _validate_correlation_pair(
    x: np.ndarray,
    y: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    x = _validate_correlation_variable(x, "First variable")
    y = _validate_correlation_variable(y, "Second variable")

    if x.size != y.size:
        raise ValueError(
            "Both variables must contain the same number of observations."
        )

    if np.ptp(x) == 0:
        raise ValueError(
            "The first variable is constant; correlation is undefined."
        )

    if np.ptp(y) == 0:
        raise ValueError(
            "The second variable is constant; correlation is undefined."
        )

    return x, y


def _validate_correlation_matrix(
    data: np.ndarray,
    min_features: int = 2,
) -> np.ndarray:
    data = np.asarray(data)

    if data.ndim != 2:
        raise ValueError("Data must be a two-dimensional matrix.")

    if not np.issubdtype(data.dtype, np.number):
        raise TypeError("Data must contain numerical values.")

    if np.issubdtype(data.dtype, np.complexfloating):
        raise TypeError("Complex-valued data is not supported.")

    data = data.astype(float, copy=False)

    if not np.all(np.isfinite(data)):
        raise ValueError(
            "Data must not contain NaN or infinite values."
        )

    observations, features = data.shape

    if observations < 2:
        raise ValueError("At least two observations are required.")

    if features < min_features:
        raise ValueError(
            f"At least {min_features} variables are required."
        )

    return data

def _validate_regression_vector(
    values: np.ndarray,
    name: str,
    minimum_size: int = 1,
) -> np.ndarray:
    array = np.asarray(values)

    if array.ndim != 1:
        raise ValueError(f"{name} must be a one-dimensional array.")

    if not np.issubdtype(array.dtype, np.number) or np.issubdtype(
        array.dtype, np.complexfloating
    ):
        raise TypeError(f"{name} must contain real numerical values.")

    if np.issubdtype(array.dtype, np.bool_):
        raise TypeError(f"{name} cannot contain boolean values.")

    array = array.astype(float)

    if array.size < minimum_size:
        raise ValueError(
            f"{name} must contain at least {minimum_size} observations."
        )

    if not np.all(np.isfinite(array)):
        raise ValueError(f"{name} must contain only finite values.")

    return array


def _validate_regression_data(
    X: np.ndarray,
    y: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    X = np.asarray(X)
    y = _validate_regression_vector(y, "Dependent variable")

    if X.ndim != 2:
        raise ValueError("Predictor data must be a two-dimensional matrix.")

    if X.shape[0] != y.size:
        raise ValueError(
            "Predictors and dependent variable must have the same "
            "number of observations."
        )

    if X.shape[1] == 0:
        raise ValueError("At least one predictor variable is required.")

    if not np.issubdtype(X.dtype, np.number) or np.issubdtype(
        X.dtype, np.complexfloating
    ):
        raise TypeError("Predictors must contain real numerical values.")

    X = X.astype(float)

    if not np.all(np.isfinite(X)):
        raise ValueError("Predictors must contain only finite values.")

    if X.shape[0] <= X.shape[1]:
        raise ValueError(
            "The number of observations must exceed the number of predictors."
        )

    design_matrix = np.column_stack((np.ones(X.shape[0]), X))

    if np.linalg.matrix_rank(design_matrix) < design_matrix.shape[1]:
        raise ValueError(
            "Predictor variables must be linearly independent."
        )

    return X, y


def _fit_linear_regression(
    X: np.ndarray,
    y: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    from sklearn.linear_model import LinearRegression

    X, y = _validate_regression_data(X, y)

    model = LinearRegression()
    model.fit(X, y)

    coefficients = np.concatenate((
        np.array([model.intercept_]),
        np.asarray(model.coef_).reshape(-1),
    ))

    predictions = model.predict(X)

    return coefficients, predictions


def _validate_matching_predictions(
    observed: np.ndarray,
    predicted: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    observed = _validate_regression_vector(
        observed, "Observed values"
    )
    predicted = _validate_regression_vector(
        predicted, "Predicted values"
    )

    if observed.size != predicted.size:
        raise ValueError(
            "Observed and predicted values must have the same length."
        )

    return observed, predicted

def _extract_scipy_scalar(result) -> float:
    return float(np.asarray(result).item())