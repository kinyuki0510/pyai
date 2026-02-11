"""Dependency injection setup for FastAPI.

Provides factory functions for services, used with Depends().
"""

import uuid

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.physics.engine import PhysicsEngine
from backend.core.services.simulation_service import SimulationService
from backend.core.services.state_service import StateService
from backend.db.repositories.particle import ParticleRepository
from backend.db.repositories.simulation import SimulationRepository
from backend.db.session import get_db

# Singletons shared across requests
_state_service = StateService()
_engine_registry: dict[uuid.UUID, PhysicsEngine] = {}


async def get_simulation_service(
    session: AsyncSession = Depends(get_db),
) -> SimulationService:
    """Provide a SimulationService instance.

    Args:
        session: Database session from dependency injection.

    Returns:
        A configured SimulationService sharing the global engine registry.
    """
    simulation_repo = SimulationRepository(session)
    particle_repo = ParticleRepository(session)
    return SimulationService(simulation_repo, particle_repo, _engine_registry)


def get_state_service() -> StateService:
    """Provide the singleton StateService instance.

    Returns:
        The application-wide StateService.
    """
    return _state_service


def get_engine_registry() -> dict[uuid.UUID, PhysicsEngine]:
    """Provide the global engine registry.

    Returns:
        The shared engine registry dictionary.
    """
    return _engine_registry
