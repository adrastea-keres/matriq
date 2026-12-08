import unittest
from types import SimpleNamespace
from uuid import uuid4

import numpy as np
from fastapi import HTTPException

from app.schemas.operation_schemas.operation_definition import (
    AggregationCategory,
    LinearAlgebraCategory,
    OperationDomain,
    OperationRequest,
    OperationRequestOperand,
    OperationResultTypeName,
    RecommendedVisual,
    StatisticalCategory,
)
from app.services.operation_services import handle_operation
from app.stores.resource_store import ResourceStore


class StubDataset:
    def __init__(self, data, filtered_data=None):
        self.data = data
        self.filtered_data = data if filtered_data is None else filtered_data
        self.filter_calls = 0

    def apply_dataset_filters(self):
        self.filter_calls += 1
        return self.filtered_data


class OperationServiceTests(unittest.IsolatedAsyncioTestCase):
    async def test_mean_uses_filtered_variable_data_and_stores_result(self):
        dataset_id = uuid4()
        variable_id = uuid4()
        dataset = StubDataset(
            {variable_id: np.array([1.0, 2.0, 100.0])},
            {variable_id: np.array([1.0, 2.0])},
        )
        app_state = SimpleNamespace(
            dataset_store={dataset_id: dataset},
            matrix_store={},
            vector_store={},
        )
        results_store = ResourceStore()
        request = OperationRequest(
            domain=OperationDomain.STATISTICS,
            category=StatisticalCategory.DESCRIPTIVE,
            operation_id="mean",
            operands=[
                OperationRequestOperand(
                    type="variable",
                    value=variable_id,
                    dataset_id=dataset_id,
                )
            ],
        )

        response = await handle_operation(request, app_state, results_store)

        result = response.operation_result
        self.assertEqual(result.result_items[0].value, 1.5)
        self.assertEqual(
            result.result_items[0].recommended_visual,
            RecommendedVisual.BAR,
        )
        self.assertIs(results_store.get(result.id), result)
        self.assertEqual(dataset.filter_calls, 1)

    async def test_median_operation_is_dispatched(self):
        dataset_id = uuid4()
        variable_id = uuid4()
        app_state = SimpleNamespace(
            dataset_store={
                dataset_id: StubDataset(
                    {variable_id: np.array([1.0, 2.0, 100.0])}
                )
            },
            matrix_store={},
            vector_store={},
        )
        request = OperationRequest(
            domain=OperationDomain.STATISTICS,
            category=StatisticalCategory.DESCRIPTIVE,
            operation_id="median",
            operands=[
                OperationRequestOperand(
                    type="variable",
                    value=variable_id,
                    dataset_id=dataset_id,
                )
            ],
        )

        response = await handle_operation(request, app_state, ResourceStore())

        self.assertEqual(response.operation_result.result_items[0].value, 2.0)

    async def test_repeated_variables_are_combined_for_covariance_matrix(self):
        dataset_id = uuid4()
        first_id, second_id = uuid4(), uuid4()
        app_state = SimpleNamespace(
            dataset_store={
                dataset_id: StubDataset(
                    {
                        first_id: np.array([1.0, 2.0, 3.0]),
                        second_id: np.array([2.0, 4.0, 6.0]),
                    }
                )
            },
            matrix_store={},
            vector_store={},
        )
        request = OperationRequest(
            domain=OperationDomain.STATISTICS,
            category=StatisticalCategory.MULTIVARIATE_ANALYSIS,
            operation_id="covariance_matrix",
            operands=[
                OperationRequestOperand(
                    type="variable", value=first_id, dataset_id=dataset_id
                ),
                OperationRequestOperand(
                    type="variable", value=second_id, dataset_id=dataset_id
                ),
            ],
        )

        response = await handle_operation(request, app_state, ResourceStore())

        self.assertEqual(
            response.operation_result.result_items[0].value,
            [[1.0, 2.0], [2.0, 4.0]],
        )

    async def test_grouped_count_accepts_categorical_variables(self):
        dataset_id = uuid4()
        group_id, first_id, second_id = uuid4(), uuid4(), uuid4()
        app_state = SimpleNamespace(
            dataset_store={
                dataset_id: StubDataset(
                    {
                        group_id: np.array(["a", "a", "b"]),
                        first_id: np.array(["x", "y", "x"]),
                        second_id: np.array([1, 2, 3]),
                    }
                )
            },
            matrix_store={},
            vector_store={},
        )
        request = OperationRequest(
            domain=OperationDomain.AGGREGATION,
            category=AggregationCategory.GROUPED,
            operation_id="grouped_count",
            operands=[
                OperationRequestOperand(
                    type="variable", value=group_id, dataset_id=dataset_id
                ),
                OperationRequestOperand(
                    type="variable", value=first_id, dataset_id=dataset_id
                ),
                OperationRequestOperand(
                    type="variable", value=second_id, dataset_id=dataset_id
                ),
            ],
        )

        response = await handle_operation(request, app_state, ResourceStore())

        table = response.operation_result.result_items[0].value
        self.assertEqual(table.columns, ["Group", "Value 1", "Value 2"])
        self.assertEqual(table.rows, [["a", 2, 2], ["b", 1, 1]])

    async def test_scipy_test_results_are_split_into_json_values(self):
        dataset_id = uuid4()
        variable_id = uuid4()
        app_state = SimpleNamespace(
            dataset_store={
                dataset_id: StubDataset({variable_id: np.array([1.0, 2.0, 3.0])})
            },
            matrix_store={},
            vector_store={},
        )
        request = OperationRequest(
            domain=OperationDomain.STATISTICS,
            category=StatisticalCategory.INFERENTIAL,
            operation_id="one_sample_t_test",
            operands=[
                OperationRequestOperand(
                    type="variable", value=variable_id, dataset_id=dataset_id
                ),
                OperationRequestOperand(type="scalar", value=0.0),
            ],
        )

        response = await handle_operation(request, app_state, ResourceStore())

        self.assertEqual(
            [item.label for item in response.operation_result.result_items],
            ["Test statistic", "P-value", "Degrees of freedom"],
        )

    async def test_vector_operation_returns_a_vector_result(self):
        first_id, second_id = uuid4(), uuid4()
        app_state = SimpleNamespace(
            dataset_store={},
            matrix_store={},
            vector_store={
                first_id: SimpleNamespace(data=np.array([1.0, 2.0])),
                second_id: SimpleNamespace(data=np.array([3.0, 4.0])),
            },
        )
        request = OperationRequest(
            domain=OperationDomain.LINEAR_ALGEBRA,
            category=LinearAlgebraCategory.VECTOR,
            operation_id="vector_add",
            operands=[
                OperationRequestOperand(type="vector", value=first_id),
                OperationRequestOperand(type="vector", value=second_id),
            ],
        )

        response = await handle_operation(request, app_state, ResourceStore())

        result_item = response.operation_result.result_items[0]
        self.assertEqual(result_item.value, [4.0, 6.0])
        self.assertEqual(result_item.type, OperationResultTypeName.VECTOR)

    async def test_two_dimensional_rotation_omits_optional_axis(self):
        vector_id = uuid4()
        app_state = SimpleNamespace(
            dataset_store={},
            matrix_store={},
            vector_store={
                vector_id: SimpleNamespace(data=np.array([1.0, 0.0]))
            },
        )
        request = OperationRequest(
            domain=OperationDomain.LINEAR_ALGEBRA,
            category=LinearAlgebraCategory.TRANSFORMATION,
            operation_id="rotation_transformation",
            operands=[
                OperationRequestOperand(type="vector", value=vector_id),
                OperationRequestOperand(type="scalar", value=np.pi / 2),
            ],
        )

        response = await handle_operation(request, app_state, ResourceStore())

        values = response.operation_result.result_items[0].value
        self.assertAlmostEqual(values[0], 0.0)
        self.assertAlmostEqual(values[1], 1.0)

    async def test_frequency_distribution_returns_a_chartable_table(self):
        dataset_id = uuid4()
        variable_id = uuid4()
        app_state = SimpleNamespace(
            dataset_store={
                dataset_id: StubDataset(
                    {variable_id: np.array(["b", "a", "b"])}
                )
            },
            matrix_store={},
            vector_store={},
        )
        request = OperationRequest(
            domain=OperationDomain.STATISTICS,
            category=StatisticalCategory.DESCRIPTIVE,
            operation_id="frequency_distribution",
            operands=[
                OperationRequestOperand(
                    type="variable", value=variable_id, dataset_id=dataset_id
                )
            ],
        )

        response = await handle_operation(request, app_state, ResourceStore())

        item = response.operation_result.result_items[0]
        self.assertEqual(item.value.columns, ["Value", "Frequency"])
        self.assertEqual(item.value.rows, [["a", 1], ["b", 2]])
        self.assertEqual(item.recommended_visual, RecommendedVisual.BAR)

    async def test_unknown_operation_returns_not_found(self):
        app_state = SimpleNamespace(
            dataset_store={},
            matrix_store={},
            vector_store={},
        )
        request = OperationRequest(
            domain=OperationDomain.STATISTICS,
            category=StatisticalCategory.DESCRIPTIVE,
            operation_id="missing_operation",
            operands=[],
        )

        with self.assertRaises(HTTPException) as raised:
            await handle_operation(request, app_state, ResourceStore())

        self.assertEqual(raised.exception.status_code, 404)


if __name__ == "__main__":
    unittest.main()