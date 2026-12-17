from io import BytesIO
import unittest

import numpy as np
from fastapi import UploadFile

from app.schemas.dataset_schemas import UploadDatasetRequest
from app.services.dataset_services import upload_dataset
from app.stores.resource_store import ResourceStore


class DatasetUploadTests(unittest.IsolatedAsyncioTestCase):
    async def test_upload_trims_whitespace_from_string_cells(self):
        dataset_store = ResourceStore()
        dataset_file = UploadFile(
            filename="groups.csv",
            file=BytesIO(
                b'category,value\n" Group A ",1\n"Group A",2\n"Group B ",3\n'
            ),
        )

        response = await upload_dataset(
            dataset_file,
            UploadDatasetRequest(title="Groups"),
            dataset_store,
        )

        dataset = dataset_store.get(response.dataset_id)
        self.assertIsNotNone(dataset)
        category = dataset.metadata.variables[0]
        values = dataset.data[category.id]

        self.assertEqual(category.type, "categorical")
        np.testing.assert_array_equal(values, ["Group A", "Group A", "Group B"])