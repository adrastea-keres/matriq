import {useState} from "react";
import {FontAwesomeIcon} from "@fortawesome/react-fontawesome";
import {faChevronRight} from "@fortawesome/free-solid-svg-icons";

export interface IInputSelectOption<T extends string> {
    value: T;
    label: string;
    description?: string;
}

interface IOperationInputSelect<T extends string> {
    options: readonly IInputSelectOption<T>[];
    value: T | null;
    placeholder: string;
    emptyMessage: string;
    onSelect: (value: T) => void;
}

export default function OperationInputSelect<T extends string,>({
    options,
    value,
    placeholder,
    emptyMessage,
    onSelect,
}: IOperationInputSelect<T>) {
    const [isDropdownOpen, setIsDropdownOpen] = useState(false);
    const [searchTerm, setSearchTerm] = useState("");
    const selectedOption = options.find((option) => option.value === value);

    // Keep filtering local to the open menu and ignore case/outer whitespace.
    const filteredOptions = options.filter((option) =>
        option.label.toLowerCase().includes(searchTerm.trim().toLowerCase())
        || option.description?.toLowerCase().includes(searchTerm.trim().toLowerCase()),
    );

    return <div className="operation-select">
        <button
            type="button"
            className="input-select input-select-large"
            onClick={() => {
                setIsDropdownOpen((previous) => !previous);
                setSearchTerm("");
            }}
        >
            <span className="input-select-text">
                {selectedOption?.label ?? placeholder}
            </span>

            <span className="input-select-arrow">
                <FontAwesomeIcon icon={faChevronRight} />
            </span>
        </button>

        {isDropdownOpen && (
            <div className="input-select-dropdown">
                <input
                    className="input-textbox input-select-search"
                    type="text"
                    placeholder="Search options..."
                    value={searchTerm}
                    onChange={(event) => setSearchTerm(event.target.value)}
                    autoFocus
                />

                {filteredOptions.length > 0
                    ? filteredOptions.map((option) => (
                        <button
                            key={option.value}
                            type="button"
                            data-selected={selectedOption?.value === option.value}
                            onClick={() => {
                                onSelect(option.value);
                                setIsDropdownOpen(false);
                                setSearchTerm("");
                            }}
                            className="input-select-dropdown-option"
                        >
                            <span className="operation-option-name">{option.label}</span>
                            {option.description && (
                                <span className="operation-option-description">
                                    {option.description}
                                </span>
                            )}
                        </button>
                    ))
                    : <span className="input-select-dropdown-empty">
                        {options.length === 0 ? emptyMessage : "No matching options"}
                    </span>
                }
            </div>
        )}
    </div>;
}