import {
    useEffect,
    useId,
    useState,
} from "react";

import {useUIStore} from "../../../../../stores/uiStore.ts";

import {
    Dropdown,
    DropdownButton,
    DropdownMenuLarge,
    DropdownMenuLargeOption,
} from "../../../../utils/Dropdown/Dropdown.tsx";

export interface IInputSelectOption<T extends string> {
    value: T;
    label: string;
    description?: string;
}

interface IOperationInputSelect<T extends string> {
    dropdownOptions: readonly IInputSelectOption<T>[];
    value: T | null;
    placeholder: string;
    emptyMessage: string;
    onSelect: (selectedValue: T) => void;
}

export default function OperationDropdown<T extends string,>({
    dropdownOptions,
    value,
    placeholder,
    emptyMessage,
    onSelect,
}: IOperationInputSelect<T>) {
    // State management logic for the dropdown menu.
    // Each component instance gets its own group ID.
    const dropdownGroupId = `operation-select-${useId()}`;

    // And subscribes to the store and only considers itself open
    // when the key maps to "options".

    // In reality, we don't really need to use "options" since
    // each OperationDropdown instance has its own group ID,
    // unlike other components which have multiple dropdown instances
    // that are subscribed to the same group ID.
    const isDropdownOpen = useUIStore(
        (state) => state.openDropdowns[dropdownGroupId] === "options",
    );

    const toggleDropdown = useUIStore(
        (state) => state.toggleDropdown,
    );

    const setDropdownOpen = useUIStore(
        (state) => state.setDropdownOpen,
    );

    useEffect(() => () => {
        setDropdownOpen(dropdownGroupId, null);
    }, [dropdownGroupId, setDropdownOpen]);



    const selectedOption = dropdownOptions.find(
        (option) => option.value === value
    );

    // We'll basically just let the search term match any
    // subtext in the option label or the option description.
    const [searchTerm, setSearchTerm] = useState("");
    const filteredOptions = dropdownOptions.filter((option) =>
        option.label.toLowerCase().includes(searchTerm.trim().toLowerCase())
        || option.description?.toLowerCase().includes(searchTerm.trim().toLowerCase()),
    );

    return <Dropdown variant="large">
        <DropdownButton
            selectedOption={selectedOption?.label ?? placeholder}
            onClick={(e) => {
                // Since it's inside a form, clicking this will attempt
                // to submit, so we'll have to prevent that behavior.
                e.preventDefault();

                // toggleDropdown logic suggests that if dropdownGroupId
                // is currently set to "options", then we'll disable the
                // dropdown. Otherwise, we enable the dropdown. Again,
                // we don't really need to use "options" in particular.
                toggleDropdown(dropdownGroupId, "options");
                setSearchTerm("");
            }}
        />

            <DropdownMenuLarge
                openingCondition={isDropdownOpen}
                searchValue={searchTerm}
                onSearch={
                    (e) =>
                        setSearchTerm(e.target.value)
                }
            >
                {filteredOptions.length > 0
                    ? filteredOptions.map((option, index) => (
                        <DropdownMenuLargeOption
                            key={index}
                            data-selected={selectedOption?.value === option.value}
                            onClick={() => {
                                onSelect(option.value);
                                setDropdownOpen(dropdownGroupId, null);
                                setSearchTerm("");
                            }}
                            label={option.label}
                            description={option.description}
                        />
                    ))
                    : <span className="dropdown-menu-empty">
                        {
                            // If there's no actual options, then display the empty message.
                            // Otherwise, the user's search term matches nothing.
                            dropdownOptions.length === 0
                                ? emptyMessage
                                : "No matching options"
                        }
                    </span>
                }
            </DropdownMenuLarge>
    </Dropdown>;
}