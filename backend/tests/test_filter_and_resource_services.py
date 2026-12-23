import unittest
from uuid import UUID, uuid4

import numpy as np
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from app.routers.dataset_router import datasets_router
from app.schemas.dataset_schemas import (
    Dataset,
    DatasetMetadata,
    DatasetVariable,
    UpdateDatasetVariableRequest,
)
from app.schemas.filter_schemas import (
    CreateFilterRequest,
    DatasetFilter,
    FilterMetadata,
    UpdateFilterRequest,
    ValueCondition,
    ValueConditionOperator,
)
from app.schemas.matrix_schemas import Matrix, MatrixMetadata
from app.schemas.vector_schemas import Vector, VectorMetadata
from app.routers.matrix_router import matrix_router
from app.routers.vector_router import vector_router
from app.services.dependencies import (
    get_dataset_store,
    get_matrix_store,
    get_vector_store,
)
from app.services.dataset_services import update_dataset_variable
from app.services.filter_services import create_filter, update_filter
from app.services.matrix_services import delete_matrix
from app.services.vector_services import delete_vector
from app.stores.resource_store import ResourceStore


def make_dataset() -> tuple[Dataset, DatasetFilter]:
    variable = DatasetVariable(
        name="value",
        type="numerical",
    )
    condition = ValueCondition(
        target_variable=variable.id,
        operator=ValueConditionOperator.GT,
        target_values=[0],
    )
    dataset_filter = DatasetFilter(
        name="Positive values",
        excludes=False,
        result_cache=np.array([1, 2]),
        conditions=[condition],
        metadata=FilterMetadata(
            observations_in=2,
            observations_out=1,
        ),
    )
    dataset = Dataset(
        title="Sample dataset",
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
        dataset_store.add(dataset.dataset_id, dataset)
        created_at = dataset_filter.metadata.created_at
        original_conditions = dataset_filter.conditions.copy()
        original_cache = dataset_filter.result_cache.copy()
        self.assertNotIn("conditions", UpdateFilterRequest.model_fields)

        response = await update_filter(
            dataset_id=dataset.dataset_id,
            filter_id=dataset_filter.filter_id,
            request=UpdateFilterRequest(
                name=dataset_filter.name,
                active=False,
            ),
            dataset_store=dataset_store,
        )

        self.assertFalse(dataset_filter.metadata.active)
        self.assertEqual(dataset_filter.metadata.created_at, created_at)
        self.assertNotIn("updated_at", response.model_dump())
        self.assertEqual(dataset_filter.conditions, original_conditions)
        np.testing.assert_array_equal(dataset_filter.result_cache, original_cache)

        await update_filter(
            dataset_id=dataset.dataset_id,
            filter_id=dataset_filter.filter_id,
            request=UpdateFilterRequest(
                name=dataset_filter.name,
                active=True,
            ),
            dataset_store=dataset_store,
        )

        self.assertTrue(dataset_filter.metadata.active)

    async def test_creation_excludes_matching_observations_by_default(self):
        dataset, dataset_filter = make_dataset()
        dataset.filters = []
        dataset_store = ResourceStore()
        dataset_store.add(dataset.dataset_id, dataset)
        condition = dataset_filter.conditions[0]

        await create_filter(
            dataset_id=dataset.dataset_id,
            request=CreateFilterRequest(
                name="Exclude positive values",
                conditions=[condition],
            ),
            dataset_store=dataset_store,
        )

        created_filter = dataset.filters[0]
        self.assertTrue(created_filter.excludes)
        np.testing.assert_array_equal(created_filter.result_cache, [0])
        self.assertEqual(created_filter.metadata.observations_in, 1)
        self.assertEqual(created_filter.metadata.observations_out, 2)
        np.testing.assert_array_equal(
            dataset.apply_dataset_filters()[dataset.metadata.variables[0].id],
            [0],
        )

    async def test_creation_can_include_matching_observations(self):
        dataset, dataset_filter = make_dataset()
        dataset.filters = []
        dataset_store = ResourceStore()
        dataset_store.add(dataset.dataset_id, dataset)

        await create_filter(
            dataset_id=dataset.dataset_id,
            request=CreateFilterRequest(
                name="Include positive values",
                conditions=dataset_filter.conditions,
                excludes=False,
            ),
            dataset_store=dataset_store,
        )

        created_filter = dataset.filters[0]
        self.assertFalse(created_filter.excludes)
        np.testing.assert_array_equal(created_filter.result_cache, [1, 2])
        self.assertEqual(created_filter.metadata.observations_in, 2)
        self.assertEqual(created_filter.metadata.observations_out, 1)
        np.testing.assert_array_equal(
            dataset.apply_dataset_filters()[dataset.metadata.variables[0].id],
            [1, 2],
        )


class ResourceDeletionTests(unittest.IsolatedAsyncioTestCase):
    async def test_delete_vector_removes_existing_vector_and_404s_when_missing(self):
        store = ResourceStore()
        vector = Vector(
            name="Example vector",
            data=np.array([1.0, 2.0]),
            metadata=VectorMetadata(),
        )
        store.add(vector.vector_id, vector)

        await delete_vector(vector.vector_id, store)

        self.assertIsNone(store.get(vector.vector_id))
        with self.assertRaises(HTTPException) as raised:
            await delete_vector(vector.vector_id, store)
        self.assertEqual(raised.exception.status_code, 404)

    async def test_delete_matrix_removes_existing_matrix_and_404s_when_missing(self):
        store = ResourceStore()
        matrix = Matrix(
            name="Example matrix",
            data=np.array([[1.0, 2.0]]),
            metadata=MatrixMetadata(),
        )
        store.add(matrix.matrix_id, matrix)

        await delete_matrix(matrix.matrix_id, store)

        self.assertIsNone(store.get(matrix.matrix_id))
        with self.assertRaises(HTTPException) as raised:
            await delete_matrix(matrix.matrix_id, store)
        self.assertEqual(raised.exception.status_code, 404)


class ResourceDeletionRouteTests(unittest.TestCase):
    def setUp(self):
        self.matrix_store = ResourceStore()
        self.vector_store = ResourceStore()
        self.dataset_store = ResourceStore()
        app = FastAPI()
        app.include_router(datasets_router)
        app.include_router(matrix_router)
        app.include_router(vector_router)
        app.dependency_overrides[get_dataset_store] = lambda: self.dataset_store
        app.dependency_overrides[get_matrix_store] = lambda: self.matrix_store
        app.dependency_overrides[get_vector_store] = lambda: self.vector_store
        self.client = TestClient(app)

    def test_get_datasets_returns_all_dataset_metadata(self):
        dataset, _ = make_dataset()
        self.dataset_store.add(dataset.dataset_id, dataset)

        response = self.client.get("/datasets")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)
        self.assertEqual(response.json()[0]["dataset_id"], str(dataset.dataset_id))
        self.assertEqual(response.json()[0]["metadata"]["filename"], "sample.csv")
        self.assertIn("created_at", response.json()[0]["metadata"])
        self.assertNotIn("updated_at", response.json()[0]["metadata"])
        self.assertNotIn("description", response.json()[0])
        self.assertNotIn("data", response.json()[0])

    def test_get_dataset_variables_returns_variables_without_descriptions(self):
        dataset, _ = make_dataset()
        self.dataset_store.add(dataset.dataset_id, dataset)

        response = self.client.get(f"/datasets/{dataset.dataset_id}")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [
            {
                "id": str(dataset.metadata.variables[0].id),
                "name": "value",
                "type": "numerical",
            }
        ])

    def test_get_matrix_and_vector_collections_returns_data_and_metadata(self):
        matrix = Matrix(
            name="Example matrix",
            data=np.array([[1.0, 2.0], [3.0, 4.0]]),
            metadata=MatrixMetadata(),
        )
        vector = Vector(
            name="Example vector",
            data=np.array([5.0, 6.0]),
            metadata=VectorMetadata(),
        )
        self.matrix_store.add(matrix.matrix_id, matrix)
        self.vector_store.add(vector.vector_id, vector)

        matrix_response = self.client.get("/matrices")
        vector_response = self.client.get("/vectors")

        self.assertEqual(matrix_response.status_code, 200)
        self.assertEqual(matrix_response.json()[0]["matrix_id"], str(matrix.matrix_id))
        self.assertEqual(matrix_response.json()[0]["name"], matrix.name)
        self.assertEqual(matrix_response.json()[0]["data"], matrix.data.tolist())
        self.assertNotIn("description", matrix_response.json()[0])
        self.assertEqual(vector_response.status_code, 200)
        self.assertEqual(vector_response.json()[0]["vector_id"], str(vector.vector_id))
        self.assertEqual(vector_response.json()[0]["name"], vector.name)
        self.assertEqual(vector_response.json()[0]["data"], vector.data.tolist())
        self.assertNotIn("description", vector_response.json()[0])

    def test_resource_creation_does_not_require_descriptions(self):
        matrix_response = self.client.post(
            "/matrices",
            json={"name": "Example matrix", "data": "1,2"},
        )
        vector_response = self.client.post(
            "/vectors",
            json={"name": "Example vector", "data": "1,2"},
        )
        dataset, _ = make_dataset()
        self.dataset_store.add(dataset.dataset_id, dataset)
        filter_response = self.client.post(
            f"/datasets/{dataset.dataset_id}/filters",
            json={"name": "Example filter", "conditions": []},
        )

        self.assertEqual(matrix_response.status_code, 200, matrix_response.text)
        self.assertEqual(vector_response.status_code, 200, vector_response.text)
        self.assertEqual(filter_response.status_code, 200, filter_response.text)

    def test_dataset_upload_converts_comma_grouped_numeric_values(self):
        response = self.client.post(
            "/datasets",
            files={
                "dataset_file": (
                    "grouped.csv",
                    b'region,population,rate,unusual\n'
                    b'North,"8,374",12.5,"1,2"\n'
                    b'South,"5,364",-0.5,"3,4"\n',
                    "text/csv",
                )
            },
            data={"title": "Grouped values"},
        )

        self.assertEqual(response.status_code, 200, response.text)
        dataset = self.dataset_store.get(UUID(response.json()["dataset_id"]))
        self.assertIsNotNone(dataset)

        variables = {variable.name: variable for variable in dataset.metadata.variables}
        self.assertEqual(variables["region"].type, "categorical")
        self.assertEqual(variables["population"].type, "numerical")
        self.assertEqual(variables["rate"].type, "numerical")
        self.assertEqual(variables["unusual"].type, "categorical")
        self.assertEqual(
            dataset.data[variables["population"].id].dtype,
            np.dtype("float64"),
        )
        np.testing.assert_array_equal(
            dataset.data[variables["population"].id],
            np.array([8374.0, 5364.0]),
        )

    def test_get_filters_returns_dataset_filters_without_internal_cache(self):
        dataset, dataset_filter = make_dataset()
        self.dataset_store.add(dataset.dataset_id, dataset)

        response = self.client.get(f"/datasets/{dataset.dataset_id}/filters")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)
        self.assertEqual(response.json()[0]["dataset_id"], str(dataset.dataset_id))
        self.assertEqual(response.json()[0]["filter_id"], str(dataset_filter.filter_id))
        self.assertEqual(response.json()[0]["conditions"][0]["type"], "value")
        self.assertEqual(response.json()[0]["name"], dataset_filter.name)
        self.assertFalse(response.json()[0]["excludes"])
        self.assertNotIn("description", response.json()[0])
        self.assertNotIn("result_cache", response.json()[0])

    def test_get_collections_return_empty_lists_and_unknown_dataset_filter_404(self):
        self.assertEqual(self.client.get("/datasets").json(), [])
        self.assertEqual(self.client.get("/matrices").json(), [])
        self.assertEqual(self.client.get("/vectors").json(), [])
        self.assertEqual(
            self.client.get(f"/datasets/{uuid4()}/filters").status_code,
            404,
        )
        self.assertEqual(
            self.client.get(f"/datasets/{uuid4()}").status_code,
            404,
        )

    def test_matrix_delete_returns_204_without_a_body(self):
        matrix = Matrix(
            name="Example matrix",
            data=np.array([[1.0, 2.0]]),
            metadata=MatrixMetadata(),
        )
        self.matrix_store.add(matrix.matrix_id, matrix)

        response = self.client.delete(f"/matrices/{matrix.matrix_id}")

        self.assertEqual(response.status_code, 204)
        self.assertEqual(response.content, b"")
        self.assertIsNone(self.matrix_store.get(matrix.matrix_id))

    def test_vector_delete_returns_204_without_a_body(self):
        vector = Vector(
            name="Example vector",
            data=np.array([1.0, 2.0]),
            metadata=VectorMetadata(),
        )
        self.vector_store.add(vector.vector_id, vector)

        response = self.client.delete(f"/vectors/{vector.vector_id}")

        self.assertEqual(response.status_code, 204)
        self.assertEqual(response.content, b"")
        self.assertIsNone(self.vector_store.get(vector.vector_id))

    def test_dataset_delete_returns_204_without_a_body(self):
        dataset, _ = make_dataset()
        self.dataset_store.add(dataset.dataset_id, dataset)

        response = self.client.delete(f"/datasets/{dataset.dataset_id}")

        self.assertEqual(response.status_code, 204)
        self.assertEqual(response.content, b"")
        self.assertIsNone(self.dataset_store.get(dataset.dataset_id))

    def test_filter_delete_returns_204_without_a_body(self):
        dataset, dataset_filter = make_dataset()
        self.dataset_store.add(dataset.dataset_id, dataset)

        response = self.client.delete(
            f"/datasets/{dataset.dataset_id}/filters/{dataset_filter.filter_id}"
        )

        self.assertEqual(response.status_code, 204)
        self.assertEqual(response.content, b"")
        self.assertIsNone(dataset.get_filter(dataset_filter.filter_id))


if __name__ == "__main__":
    unittest.main()