import type {OperationDefinitionOperand} from "../../../../../schemas/operationSchemas.ts";
import type {IInputSelectOption} from "./OperationDropdown.tsx";
import type {OperandInputType} from "./operationFormUtils.ts";

import {FormField} from "../../../../utils/Form/FormField.tsx";
import {TextBoxInput} from "../../../../utils/Input/Input.tsx";
import OperationDropdown from "./OperationDropdown.tsx";

interface IOperationOperandInput {
    inputType: OperandInputType;
    label: string;
    value: string;
    operand: OperationDefinitionOperand;

    dropdownOptions: IInputSelectOption<string>[];
    emptyMessage: string;
    onChange: (value: string, operand: OperationDefinitionOperand) => void;
}

export default function OperationOperandInput({
    inputType,
    label,
    value,
    operand,

    dropdownOptions,
    emptyMessage,
    onChange,
}: IOperationOperandInput) {
    return <FormField label={label}>
        {
            inputType === "scalar"
                // step="any" because with type="number", the default is step="1".
                ? <TextBoxInput
                    type="number"
                    step="any"
                    placeholder="Enter a number"

                    min={operand.value_min ?? undefined}
                    max={operand.value_max ?? undefined}
                    value={value}

                    onChange={
                        (e) =>
                            onChange(e.target.value, operand)
                    }
                />

                : <OperationDropdown
                    dropdownOptions={dropdownOptions}
                    value={value || null}
                    placeholder={`Choose ${operand.label.toLowerCase()}`}
                    emptyMessage={emptyMessage}
                    onSelect={
                        (selectedValue) =>
                            onChange(selectedValue, operand)
                    }
                />
        }
    </FormField>;
}