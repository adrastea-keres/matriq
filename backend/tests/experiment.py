import json
import unittest
from uuid import uuid4

import numpy as np
from fastapi.testclient import TestClient

from app.main import app
from app.schemas.dataset_schemas import Dataset, DatasetMetadata, DatasetVariable
from app.schemas.operation_schemas.operation_definition import (
    LinearAlgebraCategory,
    OperationDomain,
    AddOperationRequest,
    AddOperationRequestOperand,
    StatisticalCategory,
)


class OperationEndpointExamples(unittest.TestCase):
    def test_pca_and_svd(self):
        with TestClient(app) as client:
            # Add a small in-memory dataset for PCA.
            dataset_id = uuid4()
            age = DatasetVariable(
                name="Age",
                type="numerical",
            )
            height = DatasetVariable(
                name="Height",
                type="numerical",
            )
            dataset = Dataset(
                dataset_id=dataset_id,
                title="Example dataset",
                data={
                    age.id: np.array([20.0, 30.0, 40.0, 50.0]),
                    height.id: np.array([160.0, 170.0, 180.0, 190.0]),
                },
                metadata=DatasetMetadata(
                    filename="example.csv",
                    format="csv",
                    observations=4,
                    deleted_observations=0,
                    missing_values=0,
                    variables=[age, height],
                ),
                filters=[],
            )
            app.state.dataset_store.add(dataset_id, dataset)

            pca_request = AddOperationRequest(
                name="My PCA",
                description="Does PCA stuff",
                domain=OperationDomain.STATISTICS,
                category=StatisticalCategory.MULTIVARIATE_ANALYSIS,
                operation_id="principal_component_analysis",
                operands=[
                    AddOperationRequestOperand(
                        type="variable", value=age.id, dataset_id=dataset_id
                    ),
                    AddOperationRequestOperand(
                        type="variable", value=height.id, dataset_id=dataset_id
                    ),
                    AddOperationRequestOperand(type="scalar", value=2),
                ],
            )
            pca_response = client.post(
                "/operations",
                json=pca_request.model_dump(mode="json"),
            )
            self.assertEqual(pca_response.status_code, 200, pca_response.text)
            print("PCA response:\n" + json.dumps(pca_response.json(), indent=2))

            # Create an arbitrary rectangular matrix for SVD.
            matrix_response = client.post(
                "/matrices",
                json={
                    "name": "Example A",
                    "data": "1,2\n3,4\n5,6",
                },
            )
            self.assertEqual(matrix_response.status_code, 200, matrix_response.text)
            matrix_id = matrix_response.json()["matrix_id"]

            svd_request = AddOperationRequest(
                name="Example SVD",
                description="Singular value decomposition example",
                domain=OperationDomain.LINEAR_ALGEBRA,
                category=LinearAlgebraCategory.DECOMPOSITION,
                operation_id="svd",
                operands=[AddOperationRequestOperand(type="matrix", value=matrix_id)],
            )
            svd_response = client.post(
                "/operations",
                json=svd_request.model_dump(mode="json"),
            )
            self.assertEqual(svd_response.status_code, 200, svd_response.text)
            print("SVD response:\n" + json.dumps(svd_response.json(), indent=2))