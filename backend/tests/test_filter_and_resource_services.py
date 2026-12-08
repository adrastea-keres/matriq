import unittest

import numpy as np
from fastapi import HTTPException

from app.schemas.dataset_schemas import Dataset, DatasetMetadata, DatasetVariable
from app.schemas.filter_schemas import (
    DatasetFilter,
    FilterMetadata,
    RangeCondition,
    UpdateFilterRequest,
    ValueCondition,
    ValueConditionOperator,
)
from app.schemas.matrix_schemas import Matrix, MatrixMetadata
from app.schemas.vector_schemas import Vector, VectorMetadata
from app.services.filter_services import update_filter
from app.services.matrix_services import delete_matrix
from app.services.vector_services import delete_vector
from app.stores.resource_store import ResourceStore


def make_dataset() -> tuple[Dataset, DatasetFilter]:
    variable = DatasetVariable(name="value", type="numerical")
    condition = ValueCondition(
        target_variable=variable.id,
        operator=ValueConditionOperator.GT,
        target_values=[0],
    )
    dataset_filter = DatasetFilter(
        result_cache=np.array([1, 2]),
        conditions=[condition],
        metadata=FilterMetadata(
            observations_in=2,
            observations_out=1,
        ),
    )
    dataset = Dataset(
        data={variable.id: np.array([0, 1, 2])},
        metadata=DatasetMetadata(
            filename="sample.csv",
            format="csv",
            observations=3,
            deleted_observations=0,
            missing_values=0,
            variables=[variable],
        ),
        filters=[dataset_filter],
    )
    return dataset, dataset_filter


class FilterServiceTests(unittest.IsolatedAsyncioTestCase):
    async def test_active_can_be_toggled_without_resending_conditions(self):
        dataset, dataset_filter = make_dataset()
        dataset_store = ResourceStore()
        dataset_store.add(dataset.id, dataset)
        original_conditions = dataset_filter.conditions.copy()
        original_cache = dataset_filter.result_cache.copy()

        await update_filter(
            dataset_id=dataset.id,
            filter_id=dataset_filter.id,
            request=UpdateFilterRequest(active=False),
            dataset_store=dataset_store,
        )

        self.assertFalse(dataset_filter.metadata.active)
        self.assertEqual(dataset_filter.conditions, original_conditions)
        np.testing.assert_array_equal(dataset_filter.result_cache, original_cache)

        await update_filter(
            dataset_id=dataset.id,
            filter_id=dataset_filter.id,
            request=UpdateFilterRequest(active=True),
            dataset_store=dataset_store,
        )

        self.assertTrue(dataset_filter.metadata.active)

    async def test_condition_update_recalculates_cache_and_preserves_active(self):
        dataset, dataset_filter = make_dataset()
        dataset_store = ResourceStore()
        dataset_store.add(dataset.id, dataset)
        updated_condition = RangeCondition(
            target_variable=dataset.metadata.variables[0].id,
            min=0,
            max=2,
            inclusive=True,
        )

        await update_filter(
            dataset_id=dataset.id,
            filter_id=dataset_filter.id,
            request=UpdateFilterRequest(conditions=[updated_condition]),
            dataset_store=dataset_store,
        )

        self.assertTrue(dataset_filter.metadata.active)
        np.testing.assert_array_equal(dataset_filter.result_cache, [0, 1, 2])
        self.assertEqual(dataset_filter.metadata.observations_in, 3)
        self.assertEqual(dataset_filter.metadata.observations_out, 0)


class ResourceDeletionTests(unittest.IsolatedAsyncioTestCase):
    async def test_delete_vector_removes_existing_vector_and_404s_when_missing(self):
        store = ResourceStore()
        vector = Vector(data=np.array([1.0, 2.0]), metadata=VectorMetadata())
        store.add(vector.id, vector)

        await delete_vector(vector.id, store)

        self.assertIsNone(store.get(vector.id))
        with self.assertRaises(HTTPException) as raised:
            await delete_vector(vector.id, store)
        self.assertEqual(raised.exception.status_code, 404)

    async def test_delete_matrix_removes_existing_matrix_and_404s_when_missing(self):
        store = ResourceStore()
        matrix = Matrix(data=np.array([[1.0, 2.0]]), metadata=MatrixMetadata())
        store.add(matrix.id, matrix)

        await delete_matrix(matrix.id, store)

        self.assertIsNone(store.get(matrix.id))
        with self.assertRaises(HTTPException) as raised:
            await delete_matrix(matrix.id, store)
        self.assertEqual(raised.exception.status_code, 404)


if __name__ == "__main__":
    unittest.main()