import unittest
from types import SimpleNamespace
from uuid import uuid4

import numpy as np
from fastapi import HTTPException

from app.schemas.operation_schemas.operation_definition import (
    OperationDomain,
    AddOperationRequest,
    AddOperationRequestOperand,
    StatisticalCategory,
)
from app.services.operation_services import add_operation
from app.stores.resource_store import ResourceStore


class StubDataset:
    def __init__(self, data):
        self.data = data
        self.filter_calls = 0

    def apply_dataset_filters(self):
        self.filter_calls += 1
        return self.data


class OperationDatasetScopeTests(unittest.IsolatedAsyncioTestCase):
    async def test_variable_operands_from_different_datasets_are_rejected(self):
        first_dataset_id, second_dataset_id = uuid4(), uuid4()
        first_variable_id, second_variable_id = uuid4(), uuid4()
        first_dataset = StubDataset({first_variable_id: np.array([1.0, 2.0])})
        second_dataset = StubDataset({second_variable_id: np.array([3.0, 4.0])})
        app_state = SimpleNamespace(
            dataset_store={
                first_dataset_id: first_dataset,
                second_dataset_id: second_dataset,
            },
            matrix_store={},
            vector_store={},
        )
        request = AddOperationRequest(
            name="Dataset scope test",
            description="Checks that variable operands share a dataset",
            domain=OperationDomain.STATISTICS,
            category=StatisticalCategory.DESCRIPTIVE,
            operation_id="mean",
            operands=[
                AddOperationRequestOperand(
                    type="variable",
                    value=first_variable_id,
                    dataset_id=first_dataset_id,
                ),
                AddOperationRequestOperand(
                    type="variable",
                    value=second_variable_id,
                    dataset_id=second_dataset_id,
                ),
            ],
        )

        with self.assertRaises(HTTPException) as raised:
            await add_operation(request, app_state, ResourceStore())

        self.assertEqual(raised.exception.status_code, 400)
        self.assertEqual(
            raised.exception.detail,
            "All variable operands in one operation must belong to the same dataset.",
        )
        self.assertEqual(first_dataset.filter_calls, 0)
        self.assertEqual(second_dataset.filter_calls, 0)


if __name__ == "__main__":
    unittest.main()