from abc import ABC, abstractmethod
from typing import Generic, TypeVar
import uuid

T = TypeVar("T")


class BaseRepository(ABC, Generic[T]):
    @abstractmethod
    async def get_by_id(self, entity_id: uuid.UUID) -> T | None:
        ...

    @abstractmethod
    async def get_all(self) -> list[T]:
        ...

    @abstractmethod
    async def create(self, data: dict) -> T:
        ...

    @abstractmethod
    async def update(self, entity_id: uuid.UUID, data: dict) -> T | None:
        ...
