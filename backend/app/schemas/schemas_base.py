from pydantic import BaseModel, ConfigDict


NO_NAME = "untitled"
NO_DESCRIPTION = "No description provided."


class NumpyArrayModel(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)