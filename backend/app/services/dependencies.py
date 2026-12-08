from fastapi import Request

from app.schemas.dataset_schemas import Dataset
from app.schemas.matrix_schemas import Matrix
from app.schemas.vector_schemas import Vector
from app.schemas.operation_schemas.operation_definition import OperationResult
from app.stores.resource_store import ResourceStore


def get_dataset_store(request: Request) -> ResourceStore[Dataset]:
    return request.app.state.dataset_store

def get_matrix_store(request: Request) -> ResourceStore[Matrix]:
    return request.app.state.matrix_store

def get_vector_store(request: Request) -> ResourceStore[Vector]:
    return request.app.state.vector_store

def get_operation_result_store(request: Request) -> ResourceStore[OperationResult]:
    return request.app.state.operation_result_store