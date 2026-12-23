import numpy as np

from app.schemas.operation_schemas.operation_operands import (
    OperandGroupType,
    OperandGroupDefinition,
)
from app.schemas.operation_schemas.operation_definition import (
    OperationDomain,
    StatisticalCategory,
    OperationDefinition,
)
from app.schemas.operation_schemas.operation_registries.statistical_registries.helper_functions import (
    _validate_regression_vector,
    _fit_linear_regression,
    _validate_matching_predictions,
)

# ============================================================
# REGRESSION MODELING OPERATIONS
# ============================================================

def simple_linear_regression(
    x: np.ndarray,
    y: np.ndarray,
) -> np.ndarray:
    x = _validate_regression_vector(
        x, "Predictor variable", minimum_size=2
    )
    y = _validate_regression_vector(
        y, "Dependent variable", minimum_size=2
    )

    if x.size != y.size:
        raise ValueError(
            "Predictor and dependent variables must have the same length."
        )

    if np.all(x == x[0]):
        raise ValueError(
            "The predictor variable must contain at least two distinct values."
        )

    coefficients, _ = _fit_linear_regression(
        x.reshape(-1, 1),
        y,
    )

    return coefficients


def multiple_linear_regression(
    X: np.ndarray,
    y: np.ndarray
) -> np.ndarray:
    _, predictions = _fit_linear_regression(X, y)

    return predictions


def regression_residuals(
    observed: np.ndarray,
    predicted: np.ndarray,
) -> np.ndarray:
    observed, predicted = _validate_matching_predictions(
        observed, predicted
    )

    return observed - predicted


def residual_sum_of_squares(
    observed: np.ndarray,
    predicted: np.ndarray,
) -> float:
    residuals = regression_residuals(observed, predicted)

    return float(np.sum(residuals ** 2))


def r_squared(
    observed: np.ndarray,
    predicted: np.ndarray,
) -> float:
    observed, predicted = _validate_matching_predictions(
        observed, predicted
    )

    ss_res = np.sum((observed - predicted) ** 2)
    ss_tot = np.sum((observed - np.mean(observed)) ** 2)

    if np.isclose(ss_tot, 0):
        return 1.0 if np.isclose(ss_res, 0) else 0.0

    return float(1 - ss_res / ss_tot)


def regression_coefficients(
    X: np.ndarray,
    y: np.ndarray,
) -> np.ndarray:
    coefficients, _ = _fit_linear_regression(X, y)

    return coefficients


def polynomial_regression(
    x: np.ndarray,
    y: np.ndarray,
    degree: int,
) -> np.ndarray:
    x = _validate_regression_vector(
        x, "Predictor variable"
    )
    y = _validate_regression_vector(
        y, "Dependent variable"
    )

    if x.size != y.size:
        raise ValueError(
            "Predictor and dependent variables must have the same length."
        )

    if isinstance(degree, (bool, np.bool_)) or not isinstance(
        degree, (int, np.integer)
    ):
        raise TypeError("Polynomial degree must be an integer.")

    if degree < 1:
        raise ValueError("Polynomial degree must be at least 1.")

    if np.unique(x).size <= degree:
        raise ValueError(
            "The predictor must contain at least degree + 1 distinct values."
        )

    return np.polyfit(x, y, degree)


def logistic_regression(
    X: np.ndarray,
    y: np.ndarray,
) -> np.ndarray:
    from sklearn.linear_model import LogisticRegression

    if X.ndim != 2:
        raise ValueError("Predictors must be a two-dimensional matrix.")

    if X.shape[1] == 0:
        raise ValueError("Predictors must contain at least one feature.")

    if not np.issubdtype(X.dtype, np.number):
        raise TypeError("Predictors must be numerical.")

    if not np.all(np.isfinite(X)):
        raise ValueError("Predictors must contain only finite values.")

    y = _validate_regression_vector(
        y, "Binary outcome", minimum_size=2
    )

    if y.size != X.shape[0]:
        raise ValueError(
            "Predictors and outcome must have the same number of observations."
        )

    if np.unique(y).size != 2:
        raise ValueError(
            "Logistic regression requires exactly two outcome classes."
        )

    model = LogisticRegression()
    model.fit(X, y)

    return model.predict_proba(X)






# ============================================================
# REGRESSION MODELING OPERATION DEFINITIONS REGISTRY
# ============================================================

STATISTICS_REGRESSION_MODELING_OPERATIONS: list[OperationDefinition] = [
    OperationDefinition(
        id="simple_linear_regression",
        name="Simple Linear Regression",
        description="Fits a linear regression model using one predictor variable to estimate a numerical outcome. Returns the intercept and slope coefficients.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.REGRESSION_MODELING,
        associated_function=simple_linear_regression,

        operands=[
            OperandGroupDefinition(
                label="Predictor variable",
                type=OperandGroupType.NUMERICAL_VAR,
            ),
            OperandGroupDefinition(
                label="Dependent variable",
                type=OperandGroupType.NUMERICAL_VAR,
            ),
        ],
    ),



    OperationDefinition(
        id="multiple_linear_regression",
        name="Multiple Linear Regression",
        description="Fits a multiple linear regression model using two or more numerical predictor variables to estimate a numerical outcome. Returns the fitted values for each observation.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.REGRESSION_MODELING,
        associated_function=multiple_linear_regression,

        operands=[
            OperandGroupDefinition(
                label="Independent variables",
                type=OperandGroupType.NUMERICAL_VAR,
                operand_min=2,
                operand_max=None,
            ),
            OperandGroupDefinition(
                label="Dependent variable",
                type=OperandGroupType.NUMERICAL_VAR,
            ),
        ],
    ),



    OperationDefinition(
        id="regression_residuals",
        name="Regression Residuals",
        description="Computes the residuals of a regression model by subtracting predicted values from their corresponding observed values.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.REGRESSION_MODELING,
        associated_function=regression_residuals,

        operands=[
            OperandGroupDefinition(
                label="Observed values",
                type=OperandGroupType.NUMERICAL_VAR,
            ),
            OperandGroupDefinition(
                label="Predicted values",
                type=OperandGroupType.NUMERICAL_VAR,
            ),
        ],
    ),



    OperationDefinition(
        id="residual_sum_of_squares",
        name="Residual Sum of Squares",
        description="Computes the sum of squared residuals, measuring the total squared difference between observed and predicted values.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.REGRESSION_MODELING,
        associated_function=residual_sum_of_squares,

        operands=[
            OperandGroupDefinition(
                label="Observed values",
                type=OperandGroupType.NUMERICAL_VAR,
            ),
            OperandGroupDefinition(
                label="Predicted values",
                type=OperandGroupType.NUMERICAL_VAR,
            ),
        ],
    ),



    OperationDefinition(
        id="r_squared",
        name="R-Squared",
        description="Computes the coefficient of determination, measuring the proportion of variation in the observed outcome explained by a regression model.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.REGRESSION_MODELING,
        associated_function=r_squared,

        operands=[
            OperandGroupDefinition(
                label="Observed values",
                type=OperandGroupType.NUMERICAL_VAR,
            ),
            OperandGroupDefinition(
                label="Predicted values",
                type=OperandGroupType.NUMERICAL_VAR,
            ),
        ],
    ),



    OperationDefinition(
        id="regression_coefficients",
        name="Regression Coefficients",
        description="Estimates the intercept and predictor coefficients of a multiple linear regression model using the least squares method.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.REGRESSION_MODELING,
        associated_function=regression_coefficients,

        operands=[
            OperandGroupDefinition(
                label="Independent variables",
                type=OperandGroupType.NUMERICAL_VAR,
                operand_min=2,
                operand_max=None,
            ),
            OperandGroupDefinition(
                label="Dependent variable",
                type=OperandGroupType.NUMERICAL_VAR,
            ),
        ],
    ),



    OperationDefinition(
        id="polynomial_regression",
        name="Polynomial Regression",
        description="Fits a polynomial regression model by estimating coefficients for successive powers of a numerical predictor variable.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.REGRESSION_MODELING,
        associated_function=polynomial_regression,

        operands=[
            OperandGroupDefinition(
                label="Predictor variable",
                type=OperandGroupType.NUMERICAL_VAR,
            ),
            OperandGroupDefinition(
                label="Dependent variable",
                type=OperandGroupType.NUMERICAL_VAR,
            ),
            OperandGroupDefinition(
                label="Polynomial degree",
                type=OperandGroupType.SCALAR,
                value_min=1,
                value_default=2,
            ),
        ],
    ),



    OperationDefinition(
        id="logistic_regression",
        name="Logistic Regression",
        description="Fits a binary logistic regression model using numerical predictor variables to estimate the probabilities of belonging to each of two outcome classes.",

        domain=OperationDomain.STATISTICS,
        category=StatisticalCategory.REGRESSION_MODELING,
        associated_function=logistic_regression,

        operands=[
            OperandGroupDefinition(
                label="Predictor variables",
                type=OperandGroupType.NUMERICAL_VAR,
                operand_min=1,
                operand_max=None,
            ),
            OperandGroupDefinition(
                label="Binary outcome",
                type=OperandGroupType.CATEGORICAL_VAR,
            ),
        ],
    ),
]