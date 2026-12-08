from uuid import UUID
from datetime import datetime, timezone
from typing import TypeVar, Generic, Protocol


class MetadataProtocol(Protocol):
    updated_at: datetime

class HasMetadata(Protocol):
    metadata: MetadataProtocol

Resource = TypeVar("Resource", bound=HasMetadata)

class ResourceStore(Generic[Resource]):

    def __init__(self):
        self._resource: dict[UUID, Resource] = {}

    def add(self, resource_id: UUID, resource: Resource) -> None:
        self._resource[resource_id] = resource

    def get(self, resource_id: UUID) -> Resource | None:
        return self._resource.get(resource_id)

    def update(self, resource_id: UUID, resource: Resource) -> Resource | None:
        if not self.exists(resource_id):
            return None

        resource.metadata.updated_at = datetime.now(timezone.utc)
        self._resource[resource_id] = resource
        return resource

    def delete(self, resource_id: UUID) -> bool:
        return self._resource.pop(resource_id, None) is not None

    def exists(self, resource_id: UUID) -> bool:
        return resource_id in self._resource