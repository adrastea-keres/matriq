import unittest
from types import SimpleNamespace
from uuid import uuid4

import numpy as np
from fastapi import HTTPException

from app.schemas.operation_schemas.operation_definition import (
    AggregationCategory,
    LinearAlgebraCategory,
    OperationDomain,
    AddOperationRequest,
    AddOperationRequestOperand,
    OperationResultTypeName,
    RecommendedVisual,
    StatisticalCategory,
)
from app.services.operation_handlers.common import _combine_variable_columns
from app.services.operation_services import _get_operand_names, add_operation
from app.stores.resource_store import ResourceStore


class StubDataset:
    def __init__(self, data, filtered_data=None, variable_names=None, filters=None):
        self.data = data
        self.filtered_data = data if filtered_data is None else filtered_data
        self.filter_calls = 0
        self.variable_names = variable_names or {}
        self.filters = filters or []

    def apply_dataset_filters(self):
        self.filter_calls += 1
        return self.filtered_data

    def get_variable(self, variable_id):
        name = self.variable_names.get(variable_id)
        return SimpleNamespace(name=name) if name is not None else None


class OperationServiceTests(unittest.IsolatedAsyncioTestCase):
    async def test_mean_uses_filtered_variable_data_and_stores_result(self):
        dataset_id = uuid4()
        variable_id = uuid4()
        dataset = StubDataset(
            {variable_id: np.array([1.0, 2.0, 100.0])},
            {variable_id: np.array([1.0, 2.0])},
            {variable_id: "Age"},
            [
                SimpleNamespace(
                    name="Adults",
                    metadata=SimpleNamespace(active=True),
                ),
                SimpleNamespace(
                    name="Inactive filter",
                    metadata=SimpleNamespace(active=False),
                ),
            ],
        )
        app_state = SimpleNamespace(
            dataset_store={dataset_id: dataset},
            matrix_store={},
            vector_store={},
        )
        results_store = ResourceStore()
        request = AddOperationRequest(
            name="Test mean",
            description="Mean test",
            domain=OperationDomain.STATISTICS,
            category=StatisticalCategory.DESCRIPTIVE,
            operation_id="mean",
            operands=[
                AddOperationRequestOperand(
                    type="variable",
                    value=variable_id,
                    dataset_id=dataset_id,
                )
            ],
        )

        response = await add_operation(request, app_state, results_store)

        result = response.operation_result
        self.assertEqual(result.result_items[0].value, 1.5)
        self.assertEqual(result.domain, OperationDomain.STATISTICS)
        self.assertEqual(result.category, StatisticalCategory.DESCRIPTIVE)
        self.assertEqual(result.operation_id, "mean")
        self.assertEqual(result.operation_name, "Mean")
        self.assertEqual(result.operand_names, ["Age"])
        self.assertEqual(result.filters_applied, ["Adults"])
        self.assertEqual(
            result.result_items[0].interpretation,
            "The arithmetic mean of Age.",
        )
        self.assertEqual(
            result.result_items[0].recommended_visual,
            RecommendedVisual.BAR,
        )
        self.assertIs(results_store.get(result.id), result)
        self.assertEqual(dataset.filter_calls, 1)

    async def test_matrix_multiplication_interpretation_includes_operand_and_result_shapes(self):
        first_matrix_id = uuid4()
        second_matrix_id = uuid4()
        app_state = SimpleNamespace(
            dataset_store={},
            matrix_store={
                first_matrix_id: SimpleNamespace(
                    name="A",
                    data=np.ones((4, 3)),
                ),
                second_matrix_id: SimpleNamespace(
                    name="B",
                    data=np.ones((3, 2)),
                ),
            },
            vector_store={},
        )
        request = AddOperationRequest(
            name="Product result",
            description="Multiply two matrices",
            domain=OperationDomain.LINEAR_ALGEBRA,
            category=LinearAlgebraCategory.MATRIX,
            operation_id="matrix_multiply",
            operands=[
                AddOperationRequestOperand(type="matrix", value=first_matrix_id),
                AddOperationRequestOperand(type="matrix", value=second_matrix_id),
            ],
        )

        response = await add_operation(request, app_state, ResourceStore())

        result = response.operation_result
        self.assertEqual(result.operation_name, "Matrix Multiplication")
        self.assertEqual(result.filters_applied, [])
        self.assertEqual(
            result.result_items[0].interpretation,
            "The 4×2 matrix produced by multiplying matrices A (4×3) and B (3×2).",
        )

    def test_operand_names_use_resource_names_and_preserve_scalar_values(self):
        dataset_id = uuid4()
        variable_id = uuid4()
        matrix_id = uuid4()
        vector_id = uuid4()
        app_state = SimpleNamespace(
            dataset_store={
                dataset_id: StubDataset({}, variable_names={variable_id: "Age"})
            },
            matrix_store={
                matrix_id: SimpleNamespace(name="Design Matrix"),
            },
            vector_store={
                vector_id: SimpleNamespace(name="Weights"),
            },
        )
        request = AddOperationRequest(
            name="Test operand names",
            description="Checks the stored operand display values",
            domain=OperationDomain.LINEAR_ALGEBRA,
            category=LinearAlgebraCategory.MATRIX,
            operation_id="matrix_add",
            operands=[
                AddOperationRequestOperand(
                    type="variable", value=variable_id, dataset_id=dataset_id
                ),
                AddOperationRequestOperand(type="matrix", value=matrix_id),
                AddOperationRequestOperand(type="vector", value=vector_id),
                AddOperationRequestOperand(type="scalar", value=2),
            ],
        )

        self.assertEqual(
            _get_operand_names(request, app_state),
            ["Age", "Design Matrix", "Weights", 2],
        )

    async def test_mean_converts_numeric_string_variable_data(self):
        dataset_id = uuid4()
        variable_id = uuid4()
        app_state = SimpleNamespace(
            dataset_store={
                dataset_id: StubDataset(
                    {variable_id: np.array(["1.5", "2.5", "3.5"])}
                )
            },
            matrix_store={},
            vector_store={},
        )
        request = AddOperationRequest(
            name="Test mean",
            description="Mean test",
            domain=OperationDomain.STATISTICS,
            category=StatisticalCategory.DESCRIPTIVE,
            operation_id="mean",
            operands=[
                AddOperationRequestOperand(
                    type="variable", value=variable_id, dataset_id=dataset_id
                )
            ],
        )

        response = await add_operation(request, app_state, ResourceStore())

        self.assertEqual(response.operation_result.result_items[0].value, 2.5)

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
        request = AddOperationRequest(
            name="Test median",
            description="Median test",
            domain=OperationDomain.STATISTICS,
            category=StatisticalCategory.DESCRIPTIVE,
            operation_id="median",
            operands=[
                AddOperationRequestOperand(
                    type="variable",
                    value=variable_id,
                    dataset_id=dataset_id,
                )
            ],
        )

        response = await add_operation(request, app_state, ResourceStore())

        self.assertEqual(response.operation_result.result_items[0].value, 2.0)

    async def test_repeated_numeric_string_variables_are_combined_for_covariance_matrix(self):
        dataset_id = uuid4()
        first_id, second_id = uuid4(), uuid4()
        app_state = SimpleNamespace(
            dataset_store={
                dataset_id: StubDataset(
                    {
                        first_id: np.array(["1.0", "2.0", "3.0"]),
                        second_id: np.array(["2.0", "4.0", "6.0"]),
                    }
                )
            },
            matrix_store={},
            vector_store={},
        )
        request = AddOperationRequest(
            name="Test covariance",
            description="Covariance test",
            domain=OperationDomain.STATISTICS,
            category=StatisticalCategory.MULTIVARIATE_ANALYSIS,
            operation_id="covariance_matrix",
            operands=[
                AddOperationRequestOperand(
                    type="variable", value=first_id, dataset_id=dataset_id
                ),
                AddOperationRequestOperand(
                    type="variable", value=second_id, dataset_id=dataset_id
                ),
            ],
        )

        response = await add_operation(request, app_state, ResourceStore())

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
        request = AddOperationRequest(
            name="Test grouped operation",
            description="Grouped operation test",
            domain=OperationDomain.AGGREGATION,
            category=AggregationCategory.GROUPED,
            operation_id="grouped_count",
            operands=[
                AddOperationRequestOperand(
                    type="variable", value=group_id, dataset_id=dataset_id
                ),
                AddOperationRequestOperand(
                    type="variable", value=first_id, dataset_id=dataset_id
                ),
                AddOperationRequestOperand(
                    type="variable", value=second_id, dataset_id=dataset_id
                ),
            ],
        )

        response = await add_operation(request, app_state, ResourceStore())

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
        request = AddOperationRequest(
            name="Test inferential operation",
            description="Inferential operation test",
            domain=OperationDomain.STATISTICS,
            category=StatisticalCategory.INFERENTIAL,
            operation_id="one_sample_t_test",
            operands=[
                AddOperationRequestOperand(
                    type="variable", value=variable_id, dataset_id=dataset_id
                ),
                AddOperationRequestOperand(type="scalar", value=0.0),
            ],
        )

        response = await add_operation(request, app_state, ResourceStore())

        self.assertEqual(
            [item.label for item in response.operation_result.result_items],
            ["Test statistic", "P-value", "Degrees of freedom"],
        )
        self.assertIn(
            "Variable 1",
            response.operation_result.result_items[0].interpretation,
        )
        self.assertIn(
            "null hypothesis",
            response.operation_result.result_items[1].interpretation,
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
        request = AddOperationRequest(
            name="Test vector operation",
            description="Vector operation test",
            domain=OperationDomain.LINEAR_ALGEBRA,
            category=LinearAlgebraCategory.VECTOR,
            operation_id="vector_add",
            operands=[
                AddOperationRequestOperand(type="vector", value=first_id),
                AddOperationRequestOperand(type="vector", value=second_id),
            ],
        )

        response = await add_operation(request, app_state, ResourceStore())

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
        request = AddOperationRequest(
            name="Test rotation",
            description="Rotation test",
            domain=OperationDomain.LINEAR_ALGEBRA,
            category=LinearAlgebraCategory.TRANSFORMATION,
            operation_id="rotation_transformation",
            operands=[
                AddOperationRequestOperand(type="vector", value=vector_id),
                AddOperationRequestOperand(type="scalar", value=np.pi / 2),
            ],
        )

        response = await add_operation(request, app_state, ResourceStore())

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
        request = AddOperationRequest(
            name="Test frequency distribution",
            description="Frequency distribution test",
            domain=OperationDomain.STATISTICS,
            category=StatisticalCategory.DESCRIPTIVE,
            operation_id="frequency_distribution",
            operands=[
                AddOperationRequestOperand(
                    type="variable", value=variable_id, dataset_id=dataset_id
                )
            ],
        )

        response = await add_operation(request, app_state, ResourceStore())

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
        request = AddOperationRequest(
            name="Missing operation",
            description="Unknown operation test",
            domain=OperationDomain.STATISTICS,
            category=StatisticalCategory.DESCRIPTIVE,
            operation_id="missing_operation",
            operands=[],
        )

        with self.assertRaises(HTTPException) as raised:
            await add_operation(request, app_state, ResourceStore())

        self.assertEqual(raised.exception.status_code, 404)


class VariableColumnCombinationTests(unittest.TestCase):
    def test_combines_only_the_requested_range_without_numeric_validation(self):
        operands = [
            np.array(["unused"]),
            np.array(["a", "b"]),
            np.array(["x", "y"]),
            np.array(["unused"]),
        ]

        combined = _combine_variable_columns(operands, 1, 3)

        np.testing.assert_array_equal(
            combined,
            np.array([["a", "x"], ["b", "y"]]),
        )

    def test_numeric_validation_rejects_non_numeric_values(self):
        with self.assertRaisesRegex(TypeError, "must contain numerical data"):
            _combine_variable_columns(
                [np.array(["a", "b"])],
                0,
                require_numeric=True,
            )

    def test_numeric_validation_converts_numeric_strings(self):
        combined = _combine_variable_columns(
            [np.array(["1,000", "2,500"])],
            0,
            require_numeric=True,
        )

        np.testing.assert_array_equal(
            combined,
            np.array([[1000.0], [2500.0]]),
        )

    def test_numeric_validation_rejects_non_finite_values(self):
        with self.assertRaisesRegex(ValueError, "non-finite values"):
            _combine_variable_columns(
                [np.array([1.0, np.inf])],
                0,
                require_numeric=True,
            )


if __name__ == "__main__":
    unittest.main()