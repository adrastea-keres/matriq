import "./Badge.css";

import type {ElementType, HTMLAttributes} from "react";

export type BadgeVariant = "accent" | "primary" | "primary-inverse" | "primary-s1";

interface IBadge extends HTMLAttributes<HTMLElement> {
    as?: ElementType;
    variant: BadgeVariant;
}

export function Badge({
    as: Component = "span",
    variant,
    className,
    ...props
}: IBadge) {
    return <Component
        {...props}
        className={`badge badge-${variant} ${className ?? ""}`}
    />;
}