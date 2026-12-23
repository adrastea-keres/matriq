from uuid import UUID
import numpy as np
from fastapi import HTTPException

from app.stores.resource_store import ResourceStore
from app.schemas.filter_schemas import (
    ValueConditionOperator,
    ValueCondition,
    RangeCondition,
    FilterCondition,
    DatasetFilter,
    FilterMetadata,
    GetFilterResponse,

    CreateFilterRequest,
    CreateFilterResponse, UpdateFilterRequest, UpdateFilterResponse,
)
from app.schemas.dataset_schemas import Dataset






# ============================================================
# FILTER SERVICE HELPERS
# ============================================================

def evaluate_value_condition(
        values: np.ndarray,
        condition: ValueCondition,
):
    # Evaluate the values based on the specified comparison operator.
    if condition.operator == ValueConditionOperator.EQ:
        mask = np.isin(values, condition.target_values)

    elif condition.operator == ValueConditionOperator.NEQ:
        mask = ~np.isin(values, condition.target_values)

    elif condition.operator == ValueConditionOperator.GT:
        mask = values > condition.target_values[0]

    elif condition.operator == ValueConditionOperator.GTEQ:
        mask = values >= condition.target_values[0]

    elif condition.operator == ValueConditionOperator.LT:
        mask = values < condition.target_values[0]

    elif condition.operator == ValueConditionOperator.LTEQ:
        mask = values <= condition.target_values[0]

    # Return the Boolean mask indicating which values satisfy the condition.
    return mask

def evaluate_range_condition(
        values: np.ndarray,
        condition: RangeCondition,
):
    # Evaluate the values based on the specified range.
    if condition.inclusive:
        mask = (
                (values >= condition.min) &
                (values <= condition.max)
        )
    else:
        mask = (
                (values > condition.min) &
                (values < condition.max)
        )

    # Return the Boolean mask indicating which values fall within the range.
    return mask

def evaluate_conditions(
        dataset: Dataset,
        conditions: list[FilterCondition],
) -> np.ndarray:

    # Initialize a Boolean mask with all observations included.
    combined_mask = np.ones(
        dataset.metadata.observations,
        dtype=bool,
    )

    # Evaluate each condition against its target variable.
    for condition in conditions:
        values = dataset.data[condition.target_variable]

        if condition.type == "value":
            assert isinstance(condition, ValueCondition)
            mask = evaluate_value_condition(values, condition)

        elif condition.type == "range":
            assert isinstance(condition, RangeCondition)
            mask = evaluate_range_condition(values, condition)

        # Combine the condition results using logical AND.
        combined_mask &= mask

    # Return the indices of observations that satisfy all conditions.
    return np.flatnonzero(combined_mask)

def retrieve_result_cache(
        dataset: Dataset,
        conditions: list[FilterCondition],
        excludes: bool,
):
    # Collect the IDs of all variables in the dataset.
    variable_ids = {
        variable.id
        for variable in dataset.metadata.variables
    }

    # Validate that each condition targets an existing dataset variable.
    for condition in conditions:
        if condition.target_variable not in variable_ids:
            raise HTTPException(
                status_code=404,
                detail="Target dataset variable not found.",
            )

    # Evaluate the conditions and start with the matching observation indices.
    matching_indices = evaluate_conditions(
        dataset,
        conditions,
    )

    if not excludes:
        return matching_indices

    # When exclusions are enabled, cache every observation that did not match.
    included_mask = np.ones(dataset.metadata.observations, dtype=bool)
    included_mask[matching_indices] = False
    return np.flatnonzero(included_mask)









# ============================================================
# FILTER SERVICES
# ============================================================

async def get_filters(
        dataset_id: UUID,
        dataset_store: ResourceStore[Dataset],
) -> list[GetFilterResponse]:
    dataset = dataset_store.get(dataset_id)
    if dataset is None:
        raise HTTPException(
            status_code=404,
            detail="Dataset not found."
        )

    return [
        GetFilterResponse(
            dataset_id=dataset.dataset_id,
            filter_id=dataset_filter.filter_id,
            name=dataset_filter.name,
            excludes=dataset_filter.excludes,
            conditions=dataset_filter.conditions,
            metadata=dataset_filter.metadata,
        )
        for dataset_filter in dataset.filters
    ]


async def create_filter(
        dataset_id: UUID,
        request: CreateFilterRequest,
        dataset_store: ResourceStore[Dataset],
) -> CreateFilterResponse:
    dataset = dataset_store.get(dataset_id)
    if dataset is None:
        raise HTTPException(
            status_code=404,
            detail="Dataset not found."
        )

    result_cache = retrieve_result_cache(
        dataset,
        request.conditions,
        request.excludes,
    )

    dataset_filter_metadata = FilterMetadata(
        active=True,
        observations_in=len(result_cache),
        observations_out=dataset.metadata.observations - len(result_cache),
    )

    dataset_filter = DatasetFilter(
        name=request.name,
        excludes=request.excludes,
        result_cache=result_cache,
        conditions=request.conditions,
        metadata=dataset_filter_metadata,
    )

    dataset.filters.append(dataset_filter)

    dataset = dataset_store.update(dataset.dataset_id, dataset)
    if dataset is None:
        raise HTTPException(
            status_code=404,
            detail="Dataset not found."
        )

    return CreateFilterResponse(
        dataset_id=dataset.dataset_id,
        filter_id=dataset_filter.filter_id,
        metadata=dataset_filter.metadata,
    )







# Replaces the dataset's original filter with the updated filter.
def update_dataset_filters(
        dataset: Dataset,
        dataset_filter: DatasetFilter,
        dataset_store: ResourceStore[Dataset],
) -> Dataset:
    for i, f in enumerate(dataset.filters):
        if f.filter_id == dataset_filter.filter_id:
            dataset.filters[i] = dataset_filter
            break

    updated_dataset = dataset_store.update(dataset.dataset_id, dataset)
    if updated_dataset is None:
        raise HTTPException(
            status_code=404,
            detail="Dataset not found."
        )
    assert isinstance(updated_dataset, Dataset)

    return updated_dataset







async def update_filter(
        dataset_id: UUID,
        filter_id: UUID,
        request: UpdateFilterRequest,
        dataset_store: ResourceStore[Dataset],
) -> UpdateFilterResponse:
    dataset = dataset_store.get(dataset_id)
    if dataset is None:
        raise HTTPException(
            status_code=404,
            detail="Dataset not found."
        )

    dataset_filter = dataset.get_filter(filter_id)

    if dataset_filter is None:
        raise HTTPException(
            status_code=404,
            detail="Dataset filter not found."
        )

    dataset_filter.name = request.name

    if request.active is not None:
        dataset_filter.metadata.active = request.active

    updated_dataset = update_dataset_filters(
        dataset=dataset,
        dataset_filter=dataset_filter,
        dataset_store=dataset_store,
    )

    return UpdateFilterResponse(
        dataset_id=updated_dataset.dataset_id,
        filter_id=dataset_filter.filter_id,
    )



async def delete_filter(
        dataset_id: UUID,
        filter_id: UUID,
        dataset_store: ResourceStore[Dataset],
) -> None:
    dataset = dataset_store.get(dataset_id)
    if dataset is None:
        raise HTTPException(
            status_code=404,
            detail="Dataset not found."
        )

    original_filter_count = len(dataset.filters)

    dataset.filters = [
        f for f in  dataset.filters
        if f.filter_id != filter_id
    ]

    if len(dataset.filters) == original_filter_count:
        raise HTTPException(
            status_code=404,
            detail="Filter not found."
        )

    dataset_store.update(dataset_id, dataset)