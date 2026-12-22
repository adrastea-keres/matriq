import "./Input.css";

type InputProps = React.ComponentPropsWithoutRef<"input">;

function getInputClassName(baseClassName: string, className?: string) {
    return `${baseClassName} ${className ?? ""}`.trim();
}

export function TextBoxInput({className, ...props}: InputProps) {
    return <input
        {...props}
        className={getInputClassName("input-textbox", className)}
    />;
}

export function TextAreaInput({
    className,
    ...props
}: React.ComponentPropsWithoutRef<"textarea">) {
    return <textarea
        {...props}
        className={getInputClassName("input-textarea", className)}
    />;
}

export function RadioInput({
    className,
    ...props
}: Omit<InputProps, "type">) {
    return <input
        {...props}
        type="radio"
        className={getInputClassName("input-radio", className)}
    />;
}

export function CheckboxInput({
    className,
    ...props
}: Omit<InputProps, "type">) {
    return <input
        {...props}
        type="checkbox"
        className={getInputClassName("input-checkbox", className)}
    />;
}

export function FileInput({
    className,
    ...props
}: Omit<InputProps, "type">) {
    return <input
        {...props}
        type="file"
        className={getInputClassName("input-file", className)}
    />;
}