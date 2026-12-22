import "./Dropdown.css";

import {FontAwesomeIcon} from "@fortawesome/react-fontawesome";
import {faChevronRight} from "@fortawesome/free-solid-svg-icons";

import {TextBoxInput} from "../Input/Input.tsx";
import {Button} from "../Button/Button.tsx";



type DropdownVariant = 'large';

interface IDropdown extends React.ComponentPropsWithoutRef<"div"> {
    variant?: DropdownVariant;
    children: React.ReactNode;
}

export function Dropdown({
    children,
    variant,
    ...props
}: IDropdown) {
    return <div
        className={`
            dropdown
            ${variant && `dropdown-${variant}`}
        `}

        {...props}
    >

        {children}
    </div>
}



interface IDropdownButton extends React.ComponentPropsWithoutRef<"button"> {
    selectedOption: string;
}

export function DropdownButton({
    selectedOption,
    ...props
}: IDropdownButton) {
    return <Button
        className="dropdown-button"
        {...props}
    >
        <span className="dropdown-button-selected-option">
            {selectedOption}
        </span>

        <span className="dropdown-button-arrow">
            <FontAwesomeIcon icon={faChevronRight} />
        </span>
    </Button>;
}








interface IDropdownMenu {
    openingCondition: boolean;
    children: React.ReactNode;
}

export function DropdownMenu({
    openingCondition,
    children,
}: IDropdownMenu) {
    if (openingCondition) {
        return <div
            className="dropdown-menu"
        >
            {children}
        </div>
    }

    return null;
}

interface IDropdownMenuOption extends React.ComponentPropsWithoutRef<"button"> {
    label: string;
}

export function DropdownMenuOption({
    label,
    ...props
}: IDropdownMenuOption) {
    return <Button
        className="dropdown-menu-option"
        {...props}
    >
        {label}
    </Button>
}












interface IDropdownMenuLarge {
    openingCondition: boolean;
    searchValue: string;
    onSearch: (e: React.ChangeEvent<HTMLInputElement>) => void;

    children: React.ReactNode;
}

export function DropdownMenuLarge({
    openingCondition,
    searchValue,
    onSearch,
    children,
}: IDropdownMenuLarge) {
    if (openingCondition) {
        return <div className="dropdown-menu">
            <TextBoxInput
                className="dropdown-menu-search"
                placeholder="Search options..."
                value={searchValue}
                onChange={onSearch}
                autoFocus
            />


            {children}
        </div>;
    }

    return null;
}

interface IDropdownMenuLargeOption extends React.ComponentPropsWithoutRef<"button"> {
    label: string;
    description?: string;
}

export function DropdownMenuLargeOption({
    label,
    description,
    ...props
}: IDropdownMenuLargeOption) {
    return <Button
        className="dropdown-menu-option"
        {...props}
    >
        <span className="dropdown-menu-option-name">
            {label}
        </span>

        {description && (
            <span className="dropdown-menu-option-description">
                {description}
            </span>
        )}
    </Button>
}