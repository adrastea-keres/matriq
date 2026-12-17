import type {OperationDefinitionOperand} from "../../../../../schemas/operationSchemas.ts";
import {FormField} from "../../../../utils/Form/FormField.tsx";
import OperationInputSelect from "./OperationInputSelect.tsx";
import type {IInputSelectOption} from "./OperationInputSelect.tsx";
import type {OperandInputType} from "./operationFormUtils.ts";
import {TextBox} from "../../../../utils/Input/Input.tsx";

interface IOperationOperandInput {
    inputType: OperandInputType;
    label: string;
    value: string;
    operand: OperationDefinitionOperand;
    options: IInputSelectOption<string>[];
    emptyMessage: string;
    onChange: (value: string, operand: OperationDefinitionOperand) => void;
}

export default function OperationOperandInput({
    inputType,
    label,
    value,
    operand,
    options,
    emptyMessage,
    onChange,
}: IOperationOperandInput) {
    return <FormField label={label}>
        {inputType === "scalar" ? (
            <TextBox
                type="number"
                step="any"
                placeholder="Enter a number"
                min={operand.value_min ?? undefined}
                max={operand.value_max ?? undefined}
                value={value}
                onChange={(event) => onChange(event.target.value, operand)}
            />
        ) : (
            <OperationInputSelect
                options={options}
                value={value || null}
                placeholder={`Choose ${operand.label.toLowerCase()}`}
                emptyMessage={emptyMessage}
                onSelect={(selectedValue) => onChange(selectedValue, operand)}
            />
        )}
    </FormField>;
}