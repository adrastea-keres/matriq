from datetime import datetime, timezone
from enum import StrEnum
from uuid import UUID, uuid4
from typing import Literal, Annotated

import numpy as np
from pydantic import BaseModel, Field, model_validator

from app.schemas.schemas_base import NO_NAME, NO_DESCRIPTION, NumpyArrayModel








# ============================================================
# CONDITION SCHEMAS
# ============================================================

class ValueConditionOperator(StrEnum):
    EQ = "equals"
    NEQ = "not_equals"
    GT = "greater_than"
    GTEQ = "greater_than_equal_to"
    LT = "less_than"
    LTEQ = "less_than_equal_to"

class BaseFilterCondition(BaseModel):
    target_variable: UUID

class ValueCondition(BaseFilterCondition):
    type: Literal["value"] = "value"
    operator: ValueConditionOperator
    target_values: list[str | int | float]

    @model_validator(mode="after")
    def validate_target_values(self):
        value_condition_operators = (
            ValueConditionOperator.GT,
            ValueConditionOperator.GTEQ,
            ValueConditionOperator.LT,
            ValueConditionOperator.LTEQ,
        )

        if self.operator in value_condition_operators:
            if len(self.target_values) != 1:
                raise ValueError(
                    f"Operator '{self.operator}' requires exactly one target value."
                )

            if not isinstance(
                    self.target_values[0],
                    (int, float)
            ) or isinstance(
                    self.target_values[0],
                    bool
            ):
                raise ValueError(
                    f"Operator '{self.operator}' only supports numeric values."
                )

        return self

class RangeCondition(BaseFilterCondition):
    type: Literal["range"] = "range"
    min: int | float
    max: int | float
    inclusive: bool = True

    @model_validator(mode="after")
    def validate_min_max(self):
        if isinstance(self.min, bool) or isinstance(self.max, bool):
            raise ValueError("Range boundaries must be numeric.")

        if self.min >= self.max:
            raise ValueError(f"min must be less than max.")

        return self





# ============================================================
# DATASET FILTER SCHEMAS
# ============================================================

FilterCondition = Annotated[
    ValueCondition | RangeCondition,
    Field(discriminator="type")
]

class FilterMetadata(BaseModel):
    active: bool = True

    observations_in: int
    observations_out: int

    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class DatasetFilter(NumpyArrayModel):
    id: UUID = Field(default_factory=uuid4)
    name: str | None = NO_NAME
    description: str | None = NO_DESCRIPTION

    # Contains indices of filtered observations
    # Update every condition update or dataset replacement
    result_cache: np.ndarray
    conditions: list[FilterCondition]

    metadata: FilterMetadata




# ============================================================
# HTTP SCHEMAS
# ============================================================

class CreateFilterRequest(BaseModel):
    name: str | None = None
    description: str | None = None
    conditions: list[FilterCondition]

class CreateFilterResponse(BaseModel):
    dataset_id: UUID
    filter_id: UUID
    metadata: FilterMetadata


class UpdateFilterRequest(BaseModel):
    name: str | None = None
    description: str | None = None
    conditions: list[FilterCondition] | None = None
    active: bool | None = None

class UpdateFilterResponse(BaseModel):
    dataset_id: UUID
    filter_id: UUID
    updated_at: datetime