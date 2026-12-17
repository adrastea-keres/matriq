import unittest
from uuid import uuid4

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.routers.operation_router import operation_router
from app.schemas.operation_schemas.operation_definition import (
    OperationResult,
    OperationResultItem,
    OperationResultMetadata,
    OperationResultTypeName,
    RecommendedVisual,
)
from app.stores.resource_store import ResourceStore


class OperationRegistryRouteTests(unittest.TestCase):
    def setUp(self):
        self.app = FastAPI()
        self.app.state.operation_result_store = ResourceStore()
        self.app.include_router(operation_router)
        self.client = TestClient(self.app)

    def test_get_operations_returns_registry_definitions_without_callables(self):
        response = self.client.get("/operations")

        self.assertEqual(response.status_code, 200, response.text)
        operations_path = self.app.openapi()["paths"]["/operations"]
        self.assertIn("get", operations_path)
        self.assertIn("post", operations_path)
        definitions = response.json()
        self.assertEqual(len(definitions), 117)

        by_id = {definition["operation_id"]: definition for definition in definitions}
        self.assertEqual(len(by_id), len(definitions))
        self.assertEqual(by_id["mean"]["domain"], "statistics")
        self.assertEqual(by_id["mean"]["category"], "descriptive")
        self.assertEqual(by_id["mean"]["operands"][0]["type"], "numerical_var")
        self.assertNotIn("associated_function", by_id["mean"])

        scalar_operand = by_id["principal_component_analysis"]["operands"][-1]
        self.assertEqual(scalar_operand["type"], "scalar")
        self.assertIn("value_min", scalar_operand)
        self.assertIn("value_default", scalar_operand)

    def test_operation_results_can_be_listed_and_deleted(self):
        schema_paths = self.app.openapi()["paths"]
        self.assertIn("get", schema_paths["/operations/results"])
        self.assertIn(
            "delete",
            schema_paths["/operations/results/{operation_result_id}"],
        )

        result = OperationResult(
            name="Mean Age",
            description="Average age",
            domain="statistics",
            category="descriptive",
            operation_id="mean",
            operation_name="Mean",
            operand_names=["Age"],
            filters_applied=["Adults"],
            result_items=[
                OperationResultItem(
                    type=OperationResultTypeName.SCALAR,
                    label="Mean",
                    interpretation="The arithmetic mean of Age.",
                    value=42.0,
                    recommended_visual=RecommendedVisual.BAR,
                )
            ],
            metadata=OperationResultMetadata(),
        )
        self.app.state.operation_result_store.add(result.id, result)

        list_response = self.client.get("/operations/results")

        self.assertEqual(list_response.status_code, 200, list_response.text)
        self.assertEqual(len(list_response.json()), 1)
        result_json = list_response.json()[0]
        self.assertEqual(result_json["operation_result_id"], str(result.id))
        self.assertNotIn("id", result_json)
        self.assertEqual(result_json["domain"], "statistics")
        self.assertEqual(result_json["category"], "descriptive")
        self.assertEqual(result_json["operation_id"], "mean")
        self.assertEqual(result_json["operation_name"], "Mean")
        self.assertEqual(result_json["operand_names"], ["Age"])
        self.assertEqual(result_json["filters_applied"], ["Adults"])
        self.assertEqual(result_json["result_items"][0]["value"], 42.0)

        delete_response = self.client.delete(
            f"/operations/results/{result.id}"
        )

        self.assertEqual(delete_response.status_code, 204)
        self.assertEqual(delete_response.content, b"")
        self.assertIsNone(self.app.state.operation_result_store.get(result.id))
        self.assertEqual(
            self.client.delete(f"/operations/results/{result.id}").status_code,
            404,
        )


if __name__ == "__main__":
    unittest.main()