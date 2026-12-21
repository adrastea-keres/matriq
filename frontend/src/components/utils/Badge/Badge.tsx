import "./Badge.css";

export type BadgeVariant = "accent" | "primary" | "primary-inverse" | "primary-s1";

interface IBadge extends React.ComponentPropsWithoutRef<"span"> {
    variant: BadgeVariant;
    children: React.ReactNode;
}

export function Badge({
    variant,
    children,
    className,
    ...props
}: IBadge) {
    return <span
        {...props}
        className={`badge badge-${variant} ${className ?? ""}`}
    >
        {children}
    </span>;
}