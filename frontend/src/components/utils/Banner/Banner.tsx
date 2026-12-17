import "./Banner.css";
import {FontAwesomeIcon} from "@fortawesome/react-fontawesome";
import type {IconDefinition} from "@fortawesome/free-regular-svg-icons";

type BannerType = 'info' | 'success' | 'error' | 'interpretation';
type BannerSize = 'small';

interface IBanner extends React.ComponentPropsWithoutRef<"div"> {
    bannerType?: BannerType;
    bannerSize?: BannerSize;
    icon: IconDefinition;
    text: string;
}

function getBannerClassName(
    bannerSize?: BannerSize,
    bannerType?: BannerType,
    className?: string
): string {
    let buttonClassName = "banner";

    switch (bannerSize) {
        case "small":
            buttonClassName += " banner-small";
            break;
    }

    switch (bannerType) {
        case "info":
            buttonClassName += " banner-info";
            break;
        case "success":
            buttonClassName += " banner-success";
            break;
        case "error":
            buttonClassName += " banner-error";
            break;
        case "interpretation":
            buttonClassName += " banner-interpretation";
            break;
    }

    if (className) buttonClassName += ` ${className}`;

    return buttonClassName;
}

export default function Banner({
    icon,
    text,
    bannerType,
    bannerSize,
    className,
    ...props
}: IBanner) {
    return <div
        {...props}
        className={getBannerClassName(bannerSize, bannerType, className)}
    >
        <span className="banner-icon">
            <FontAwesomeIcon icon={icon} />
        </span>

        <span className="banner-text">
            {text}
        </span>
    </div>
}