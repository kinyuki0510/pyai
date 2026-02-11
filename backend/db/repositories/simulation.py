"""Simulation repository.

Provides data access operations specific to simulations.
"""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.db.repositories.base import BaseRepository
from backend.models.database.simulation import SimulationModel


class SimulationRepository(BaseRepository[SimulationModel]):
    """Repository for simulation CRUD operations."""

    def __init__(self, session: AsyncSession) -> None:
        """Initialize the simulation repository.

        Args:
            session: The async database session.
        """
        super().__init__(SimulationModel, session)

    async def get_with_particles(self, id: uuid.UUID) -> SimulationModel | None:
        """Retrieve a simulation with its particles eagerly loaded.

        Args:
            id: The UUID of the simulation.

        Returns:
            The simulation with particles, or None if not found.
        """
        result = await self._session.execute(
            select(SimulationModel)
            .options(selectinload(SimulationModel.particles))
            .where(SimulationModel.id == id)
        )
        return result.scalar_one_or_none()

    async def get_all_with_particles(self) -> list[SimulationModel]:
        """Retrieve all simulations with their particles eagerly loaded.

        Returns:
            List of simulations with particles.
        """
        result = await self._session.execute(
            select(SimulationModel).options(selectinload(SimulationModel.particles))
        )
        return list(result.scalars().all())
