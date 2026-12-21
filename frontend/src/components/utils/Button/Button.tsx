import "./Button.css";

type ButtonVariant = "primary" | "primary-inverse" | "accent";
type ButtonSize = "large" | "small";

interface IButton extends React.ComponentPropsWithoutRef<"button"> {
    size?: ButtonSize;
    variant?: ButtonVariant;
}

interface ILinkButton extends React.ComponentPropsWithoutRef<"a"> {
    size?: ButtonSize;
    variant?: ButtonVariant;
}

function getButtonClassName(
    size?: ButtonSize,
    variant?: ButtonVariant,
    className?: string
): string {
    return `
        button-base
        ${size && `button-${size}`}
        ${variant && `button-${variant}`}
        ${className ?? ""}
    `;
}

// Button component
export function Button({
    children,
    size,
    variant,
    className,
    ...props
}: IButton) {
    return (
        <button
            className={getButtonClassName(size, variant, className)}
            {...props}
        >
            {children}
        </button>
    );
}

// LinkButton component
export function LinkButton({
    children,
    size,
    variant,
    className,
    ...props
}: ILinkButton) {
    return (
        <a
            className={getButtonClassName(size, variant, className)}
            {...props}
        >
            {children}
        </a>
    );
}