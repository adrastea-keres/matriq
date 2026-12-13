from pydantic import BaseModel, ConfigDict


class NumpyArrayModel(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)