from uuid import UUID
from typing import TypeVar, Generic


Resource = TypeVar("Resource")

class ResourceStore(Generic[Resource]):

    def __init__(self):
        self._resource: dict[UUID, Resource] = {}

    def add(self, resource_id: UUID, resource: Resource) -> None:
        self._resource[resource_id] = resource

    def get(self, resource_id: UUID) -> Resource | None:
        return self._resource.get(resource_id)

    def get_all(self) -> list[Resource]:
        return list(self._resource.values())

    def update(self, resource_id: UUID, resource: Resource) -> Resource | None:
        if not self.exists(resource_id):
            return None

        self._resource[resource_id] = resource
        return resource

    def delete(self, resource_id: UUID) -> bool:
        return self._resource.pop(resource_id, None) is not None

    def exists(self, resource_id: UUID) -> bool:
        return resource_id in self._resource