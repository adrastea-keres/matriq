interface IFormField extends React.ComponentPropsWithoutRef<"div"> {
    label: React.ReactNode;
    htmlFor?: string;
}

export function FormField({
    children,
    className,
    htmlFor,
    label,
    ...props
}: IFormField) {
    return <div
        {...props}
        className={`input-item ${className ?? ""}`}
    >
        <label htmlFor={htmlFor}>{label}</label>
        {children}
    </div>;
}