import "./Form.css";
import {forwardRef} from "react";
import {Button} from "../Button/Button.tsx";

interface IForm extends React.ComponentPropsWithoutRef<"form"> {}

export const Form = forwardRef<HTMLFormElement, IForm>(
    function Form(
        { children, className, ...props },
        ref
    ) {
        return (
            <form
                {...props}
                ref={ref}
                className={`input-form ${className ?? ""}`}
            >
                {children}
            </form>
        );
    }
);

interface IFormSubmit extends React.ComponentPropsWithoutRef<"button"> {}

export function FormSubmit({
    children,
    className,
    ...props
}: IFormSubmit) {
    return <Button
        {...props}
        type="submit"
        className={`input-submit ${className ?? ""}`}
    >{children}</Button>
}

