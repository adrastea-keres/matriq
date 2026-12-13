from datetime import datetime, timezone
from enum import StrEnum, auto
from collections.abc import Callable
from typing import Any, Literal
from uuid import UUID, uuid4

from pydantic import BaseModel, model_validator, Field

from app.schemas.operation_schemas.operation_operands import OperationOperand







# ============================================================
# DOMAIN AND CATEGORY ENUMS
# ============================================================

class OperationDomain(StrEnum):
    STATISTICS              = auto()
    LINEAR_ALGEBRA          = auto()
    AGGREGATION             = auto()


class StatisticalCategory(StrEnum):
    DESCRIPTIVE             = auto()
    INFERENTIAL             = auto()
    MULTIVARIATE_ANALYSIS   = auto()
    CORRELATION             = auto()
    # Won't implement this for the time being
    # ASSOCIATION             = auto()
    REGRESSION_MODELING     = auto()


class LinearAlgebraCategory(StrEnum):
    VECTOR                  = auto()
    MATRIX                  = auto()
    LINEAR_SYSTEM           = auto()
    DECOMPOSITION           = auto()
    TRANSFORMATION          = auto()


class AggregationCategory(StrEnum):
    NON_GROUPED             = auto()
    GROUPED                 = auto()
    WINDOW                  = auto()


OperationCategory = (
    StatisticalCategory
    | LinearAlgebraCategory
    | AggregationCategory
)










# ============================================================
# OPERATION DEFINITION SCHEMAS
# ============================================================

# Used by the frontend to display operations.
# The backend uses the associated function to compute results.
class OperationDefinition(BaseModel):
    id: str
    name: str
    description: str

    domain: OperationDomain
    category: OperationCategory
    operands: list[OperationOperand]

    associated_function: Callable[..., Any]

    @model_validator(mode="after")
    def validate_category_domain(self):
        valid_categories = {
            OperationDomain.STATISTICS: StatisticalCategory,
            OperationDomain.LINEAR_ALGEBRA: LinearAlgebraCategory,
            OperationDomain.AGGREGATION: AggregationCategory,
        }

        if not isinstance(self.category, valid_categories[self.domain]):
            raise ValueError(
                f"Category {self.category} does not belong to "
                f"domain {self.domain}."
            )

        return self


class GetOperationDefinitionResponse(BaseModel):
    operation_id: str
    name: str
    description: str

    domain: OperationDomain
    category: OperationCategory
    operands: list[OperationOperand]








# ============================================================
# OPERATION RESULT SCHEMAS
# ============================================================

# Not to be confused with OperationResultType.
# This one is for the frontend to decide how it'll be displayed.
class OperationResultTypeName(StrEnum):
    SCALAR                  = auto()
    VECTOR                  = auto()
    MATRIX                  = auto()
    TEXT                    = auto()
    CATEGORICAL_VECTOR      = auto()
    TABLE                   = auto()


class RecommendedVisual(StrEnum):
    BAR                     = auto()
    HISTOGRAM               = auto()
    BOX_PLOT                = auto()
    LINE                    = auto()
    SCATTER                 = auto()
    HEATMAP                 = auto()
    TABLE                   = auto()
    NUMBER                  = auto()
    TEXT                    = auto()


type Scalar                 = int | float
type Vector                 = list[Scalar]
type Matrix                 = list[Vector]
type Text                   = str
type CategoricalVector      = list[Text]
type TableCell = Scalar | Text | None

class Table(BaseModel):
    columns: list[str]
    rows: list[list[TableCell]]

    @model_validator(mode="after")
    def validate_rows(self):
        for index, row in enumerate(self.rows):
            if len(row) != len(self.columns):
                raise ValueError(
                    f"Row {index} has {len(row)} cells, "
                    f"but expected {len(self.columns)}."
                )

        return self

type OperationResultType    = (
    Scalar
    | Vector
    | Matrix
    | Text
    | CategoricalVector
    | Table
)

class OperationResultItem(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    type: OperationResultTypeName

    label: str
    interpretation: str

    value: OperationResultType
    recommended_visual: RecommendedVisual | None = None

class OperationResultMetadata(BaseModel):
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class OperationResult(BaseModel):
    id: UUID = Field(default_factory=uuid4)

    name: str
    description: str
    domain: OperationDomain
    category: OperationCategory
    operation_id: str
    operand_names: list[str | Scalar]

    result_items: list[OperationResultItem]
    metadata: OperationResultMetadata


class GetOperationResultResponse(BaseModel):
    operation_result_id: UUID
    name: str
    description: str
    domain: OperationDomain
    category: OperationCategory
    operation_id: str
    operand_names: list[str | Scalar]

    result_items: list[OperationResultItem]
    metadata: OperationResultMetadata










# ============================================================
# HTTP SCHEMAS
# ============================================================

# Supplied by the frontend.
# This is used by the backend to recognize which type of resource
# the UUID belongs to, specifically by the UUID resolver function.
type OperationRequestOperandType = Literal[
    "variable",
    "vector",
    "matrix",
    "scalar",
]

class OperationRequestOperand(BaseModel):
    type: OperationRequestOperandType
    value: UUID | Scalar

    dataset_id: UUID | None = None

    @model_validator(mode="after")
    def validate_scalar_operand(self):
        if self.type == "scalar":
            if isinstance(self.value, UUID):
                raise ValueError(
                    "Scalar operands must contain numeric values."
                )

            if isinstance(self.value, bool):
                raise ValueError(
                    "Scalar operands cannot be boolean."
                )

            if not isinstance(self.value, (int, float)):
                raise TypeError(
                    "Scalar operands must be numeric."
                )

            if self.dataset_id is not None:
                raise ValueError(
                    "Scalar operands cannot have a dataset ID."
                )

        return self

    @model_validator(mode="after")
    def validate_variable_operand(self):
        if self.type != "scalar":
            if not isinstance(self.value, UUID):
                raise ValueError(
                    "Reference operands must contain a UUID."
                )

        if self.type != "variable" and self.dataset_id is not None:
            raise ValueError(
                "Dataset ID can only be supplied for variable operands."
            )

        if self.type == "variable" and self.dataset_id is None:
            raise ValueError(
                "Variable operands require a dataset ID."
            )

        return self

class OperationRequest(BaseModel):
    name: str
    description: str

    domain: OperationDomain
    category: OperationCategory
    operation_id: str
    operands: list[OperationRequestOperand]

class OperationResponse(BaseModel):
    operation_result: OperationResult