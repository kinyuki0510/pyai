"""Particle repository.

Provides data access operations specific to particles.
"""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.db.repositories.base import BaseRepository
from backend.models.database.particle import ParticleModel


class ParticleRepository(BaseRepository[ParticleModel]):
    """Repository for particle CRUD operations."""

    def __init__(self, session: AsyncSession) -> None:
        """Initialize the particle repository.

        Args:
            session: The async database session.
        """
        super().__init__(ParticleModel, session)

    async def get_by_simulation(self, simulation_id: uuid.UUID) -> list[ParticleModel]:
        """Retrieve all particles belonging to a simulation.

        Args:
            simulation_id: The UUID of the parent simulation.

        Returns:
            List of particles in the simulation.
        """
        result = await self._session.execute(
            select(ParticleModel).where(ParticleModel.simulation_id == simulation_id)
        )
        return list(result.scalars().all())

    async def delete_by_simulation(self, simulation_id: uuid.UUID) -> int:
        """Delete all particles belonging to a simulation.

        Args:
            simulation_id: The UUID of the parent simulation.

        Returns:
            Number of particles deleted.
        """
        particles = await self.get_by_simulation(simulation_id)
        for particle in particles:
            await self._session.delete(particle)
        await self._session.flush()
        return len(particles)
