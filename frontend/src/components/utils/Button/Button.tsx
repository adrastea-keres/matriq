import "./Button.css";

type ButtonType = "primary" | "primary-inverse" | "accent";
type ButtonSize = "large" | "small";

interface IButton extends React.ComponentPropsWithoutRef<"button"> {
    buttonSize?: ButtonSize;
    buttonType?: ButtonType;
}

interface ILinkButton extends React.ComponentPropsWithoutRef<"a"> {
    buttonSize?: ButtonSize;
    buttonType?: ButtonType;
}

function getButtonClassName(
    buttonSize?: ButtonSize,
    buttonType?: ButtonType,
    className?: string
): string {
    let buttonClassName = "button-base";

    switch (buttonSize) {
        case "large":
            buttonClassName += " button-large";
            break;
        case "small":
            buttonClassName += " button-small";
            break;
    }

    switch (buttonType) {
        case "primary":
            buttonClassName += " button-primary";
            break;
        case "primary-inverse":
            buttonClassName += " button-primary-inverse";
            break;
        case "accent":
            buttonClassName += " button-accent";
            break;
    }

    if (className) buttonClassName += ` ${className}`;

    return buttonClassName;
}

// Button component
export function Button({
    children,
    buttonSize,
    buttonType,
    className,
    ...props
}: IButton) {
    return (
        <button
            className={getButtonClassName(buttonSize, buttonType, className)}
            {...props}
        >
            {children}
        </button>
    );
}

// LinkButton component
export function LinkButton({
    children,
    buttonSize,
    buttonType,
    className,
    ...props
}: ILinkButton) {
    return (
        <a
            className={getButtonClassName(buttonSize, buttonType, className)}
            {...props}
        >
            {children}
        </a>
    );
}