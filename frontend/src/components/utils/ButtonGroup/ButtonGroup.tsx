import "./ButtonGroup.css";

import {Button} from "../Button/Button.tsx";

interface IButtonGroup extends React.ComponentPropsWithoutRef<"div"> {}

export function ButtonGroup({children, className, ...props}: IButtonGroup) {
    return <div
        {...props}
        className={`button-group ${className ?? ""}`}
    >
        {children}
    </div>;
}

type ButtonGroupItemProps = React.ComponentProps<typeof Button> & {
    active?: boolean;
};

export function ButtonGroupItem({
    active = false,
    className,
    type,
    ...props
}: ButtonGroupItemProps) {
    return <Button
        {...props}
        type={type ?? "button"}
        className={`button-group-item ${active ? "active" : ""} ${className ?? ""}`}
    />;
}