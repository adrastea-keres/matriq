import "./Banner.css";
import {FontAwesomeIcon} from "@fortawesome/react-fontawesome";
import type {IconDefinition} from "@fortawesome/free-regular-svg-icons";

type BannerVariant  = 'info' | 'success' | 'error' | 'interpretation';
type BannerSize     = 'small';

interface IBanner extends React.ComponentPropsWithoutRef<"div"> {
    variant?: BannerVariant;
    size?: BannerSize;
    icon: IconDefinition;
    text: string;
}

export default function Banner({
    icon,
    text,
    variant,
    size,
    className,
    ...props
}: IBanner) {
    return <div
        {...props}
        className={`
            banner
            ${size && `banner-${size}`}
            ${variant && `banner-${variant}`}
            ${className ?? ""}
        `}
    >
        <span className="banner-icon">
            <FontAwesomeIcon icon={icon} />
        </span>

        <span className="banner-text">
            {text}
        </span>
    </div>
}