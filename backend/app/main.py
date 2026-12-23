from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import (
    dataset_router,
    matrix_router,
    vector_router,
    operation_router,
)
from app.stores.resource_store import ResourceStore


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.dataset_store             = ResourceStore()
    app.state.matrix_store              = ResourceStore()
    app.state.vector_store              = ResourceStore()
    app.state.operation_result_store    = ResourceStore()

    yield

app = FastAPI(lifespan=lifespan)

# noinspection PyTypeChecker
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(dataset_router.datasets_router)
app.include_router(matrix_router.matrix_router)
app.include_router(vector_router.vector_router)
app.include_router(operation_router.operation_router)