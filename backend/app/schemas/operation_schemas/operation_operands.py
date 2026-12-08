from enum import StrEnum, auto

from pydantic import BaseModel, Field, model_validator


class OperandRole(StrEnum):
    DEPENDENT_VAR           = auto()
    INDEPENDENT_VAR         = auto()
    GROUPING_VAR            = auto()
    NOT_APPLICABLE          = auto()




class OperandType(StrEnum):
    ANY_VAR                 = auto()
    IDENTIFIER_VAR          = auto()
    NUMERICAL_VAR           = auto()
    CATEGORICAL_VAR         = auto()
    MATRIX                  = auto()
    VECTOR                  = auto()
    SCALAR                  = auto()






class OperandConstraint(StrEnum):
    # Matrix constraints
    SQUARE                  = auto()
    INVERTIBLE              = auto()
    SINGULAR                = auto()
    SYMMETRIC               = auto()
    DIAGONAL                = auto()
    LOWER_TRIANGULAR        = auto()
    UPPER_TRIANGULAR        = auto()

    # Vector constraints
    NON_EMPTY               = auto()
    NON_ZERO                = auto()
    NORMALIZED              = auto()
    UNIT_VECTOR             = auto()
    LINEARLY_INDEPENDENT    = auto()


class OperationOperand(BaseModel):
    label: str | None = None
    role: OperandRole = OperandRole.NOT_APPLICABLE

    type: OperandType
    constraints: list[OperandConstraint] | None = None

    operand_min: int = Field(default=1, ge=0)
    operand_max: int | None = Field(default=1, ge=1)

    value_min: int | float | None = None
    value_max: int | float | None = None
    value_exclusive: bool = False
    value_default: int | float | None = None

    @model_validator(mode="after")
    def validate_operand_count(self):
        if self.operand_max is not None and self.operand_min > self.operand_max:
            raise ValueError(
                "Minimum operands cannot exceed maximum operands."
            )

        return self

    @model_validator(mode="after")
    def validate_values(self):
        value_fields = (
            self.value_min,
            self.value_max,
            self.value_default,
        )

        if self.type != OperandType.SCALAR:
            if any(value is not None for value in value_fields):
                raise ValueError(
                    "Value fields can only be used with SCALAR operand type."
                )

            if self.value_exclusive:
                raise ValueError(
                    "value_exclusive can only be used with SCALAR operand type."
                )

            return self

        if self.value_min is not None and self.value_max is not None:
            if self.value_min > self.value_max:
                raise ValueError(
                    "Minimum value cannot exceed maximum value."
                )

        if self.value_default is not None:
            if self.value_min is not None:
                if self.value_exclusive:
                    if self.value_default <= self.value_min:
                        raise ValueError("Default value must be greater than minimum value.")
                elif self.value_default < self.value_min:
                    raise ValueError("Default value cannot be less than minimum value.")

            if self.value_max is not None:
                if self.value_exclusive:
                    if self.value_default >= self.value_max:
                        raise ValueError("Default value must be less than maximum value.")
                elif self.value_default > self.value_max:
                    raise ValueError("Default value cannot exceed maximum value.")

        return self

    @model_validator(mode="after")
    def default_label(self):
        if self.label is not None:
            return self

        match self.type:
            case OperandType.ANY_VAR:
                self.label = "Variable"
            case OperandType.NUMERICAL_VAR:
                self.label = "Numerical variable"
            case OperandType.CATEGORICAL_VAR:
                self.label = "Categorical variable"
            case OperandType.IDENTIFIER_VAR:
                self.label = "Identifier variable"
            case OperandType.MATRIX:
                self.label = "Matrix"
            case OperandType.VECTOR:
                self.label = "Vector"
            case OperandType.SCALAR:
                self.label = "Scalar"

        return self