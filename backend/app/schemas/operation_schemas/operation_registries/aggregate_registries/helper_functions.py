import numpy as np

def _validate_aggregate_vector(
    data: np.ndarray,
    name: str = "Variable",
) -> np.ndarray:
    data = np.asarray(data)

    if data.ndim != 1:
        raise ValueError(f"{name} must be one-dimensional.")

    return data


def _validate_numerical_aggregate(
    data: np.ndarray,
    name: str = "Variable",
) -> np.ndarray:
    data = _validate_aggregate_vector(data, name)

    if not np.issubdtype(data.dtype, np.number):
        raise TypeError(f"{name} must contain numerical values.")

    if np.issubdtype(data.dtype, np.complexfloating):
        raise TypeError(f"{name} must contain real numerical values.")

    if np.issubdtype(data.dtype, np.bool_):
        raise TypeError(f"{name} must contain real numerical values.")

    data = data[~np.isnan(data)]

    if data.size == 0:
        raise ValueError(f"{name} must contain at least one valid observation.")

    return data

def _validate_grouped_data(
    groups: np.ndarray,
    data: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    groups = np.asarray(groups)
    data = np.asarray(data)

    if groups.ndim != 1:
        raise ValueError("Grouping variable must be one-dimensional.")

    if data.ndim != 2:
        raise ValueError("Aggregation data must be a two-dimensional matrix.")

    if groups.size != data.shape[0]:
        raise ValueError(
            "Grouping variable and aggregation data must have "
            "the same number of observations."
        )

    if data.shape[1] == 0:
        raise ValueError("At least one variable must be supplied for aggregation.")

    return groups, data

def _validate_window_data(data: np.ndarray) -> np.ndarray:
    data = np.asarray(data)

    if data.ndim != 1:
        raise ValueError("Window operations require a one-dimensional variable.")

    if not np.issubdtype(data.dtype, np.number):
        raise TypeError("Window operations require numerical data.")

    if np.issubdtype(data.dtype, np.complexfloating):
        raise TypeError("Window operations do not support complex values.")

    if data.size == 0:
        raise ValueError("The input variable cannot be empty.")

    if np.any(np.isinf(data)):
        raise ValueError("Input data cannot contain infinite values.")

    return data.astype(float, copy=False)


def _validate_window_size(
    window_size: int,
    data_size: int,
) -> int:
    if isinstance(window_size, (bool, np.bool_)) or not isinstance(
        window_size, (int, np.integer)
    ):
        raise TypeError("Window size must be an integer.")

    if window_size < 1:
        raise ValueError("Window size must be at least 1.")

    if window_size > data_size:
        raise ValueError(
            "Window size cannot exceed the number of observations."
        )

    return int(window_size)