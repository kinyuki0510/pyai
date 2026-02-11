"""Generic repository base class.

Provides common CRUD operations for all repositories
using the Repository pattern with SQLAlchemy 2.0 async API.
"""

import uuid
from typing import Generic, TypeVar

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.db.base import Base

ModelT = TypeVar("ModelT", bound=Base)


class BaseRepository(Generic[ModelT]):
    """Generic async repository providing common CRUD operations.

    Type Parameters:
        ModelT: The SQLAlchemy ORM model type.
    """

    def __init__(self, model: type[ModelT], session: AsyncSession) -> None:
        """Initialize the repository.

        Args:
            model: The SQLAlchemy model class.
            session: The async database session.
        """
        self._model = model
        self._session = session

    async def get(self, id: uuid.UUID) -> ModelT | None:
        """Retrieve a record by its UUID primary key.

        Args:
            id: The UUID of the record to retrieve.

        Returns:
            The model instance, or None if not found.
        """
        result = await self._session.get(self._model, id)
        return result

    async def get_all(self) -> list[ModelT]:
        """Retrieve all records of this model type.

        Returns:
            List of all model instances.
        """
        result = await self._session.execute(select(self._model))
        return list(result.scalars().all())

    async def create(self, instance: ModelT) -> ModelT:
        """Persist a new record to the database.

        Args:
            instance: The model instance to create.

        Returns:
            The created model instance with populated fields.
        """
        self._session.add(instance)
        await self._session.flush()
        await self._session.refresh(instance)
        return instance

    async def update(self, instance: ModelT) -> ModelT:
        """Update an existing record in the database.

        Args:
            instance: The model instance with updated fields.

        Returns:
            The updated model instance.
        """
        self._session.add(instance)
        await self._session.flush()
        await self._session.refresh(instance)
        return instance

    async def delete(self, instance: ModelT) -> None:
        """Delete a record from the database.

        Args:
            instance: The model instance to delete.
        """
        await self._session.delete(instance)
        await self._session.flush()
