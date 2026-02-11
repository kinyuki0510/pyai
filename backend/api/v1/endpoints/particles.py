"""Particle REST API endpoints."""

import uuid

from fastapi import APIRouter, Depends

from backend.core.services.simulation_service import SimulationService
from backend.dependencies import get_simulation_service
from backend.models.schemas.particle import (
    ParticleCreate,
    ParticleResponse,
    ParticleUpdate,
)

router = APIRouter(prefix="/simulations/{simulation_id}/particles", tags=["particles"])


@router.get("", response_model=list[ParticleResponse])
async def list_particles(
    simulation_id: uuid.UUID,
    service: SimulationService = Depends(get_simulation_service),
) -> list[ParticleResponse]:
    """List all particles in a simulation."""
    simulation = await service.get_simulation_with_particles(simulation_id)
    return [ParticleResponse.model_validate(p) for p in simulation.particles]


@router.post("", response_model=ParticleResponse, status_code=201)
async def add_particle(
    simulation_id: uuid.UUID,
    data: ParticleCreate,
    service: SimulationService = Depends(get_simulation_service),
) -> ParticleResponse:
    """Add a particle to a simulation."""
    particle = await service.add_particle(simulation_id, data)
    return ParticleResponse.model_validate(particle)


@router.put("/{particle_id}", response_model=ParticleResponse)
async def update_particle(
    simulation_id: uuid.UUID,
    particle_id: uuid.UUID,
    data: ParticleUpdate,
    service: SimulationService = Depends(get_simulation_service),
) -> ParticleResponse:
    """Update a particle's properties."""
    particle = await service.update_particle(simulation_id, particle_id, data)
    return ParticleResponse.model_validate(particle)


@router.delete("/{particle_id}", status_code=204)
async def delete_particle(
    simulation_id: uuid.UUID,
    particle_id: uuid.UUID,
    service: SimulationService = Depends(get_simulation_service),
) -> None:
    """Delete a particle from a simulation."""
    await service.delete_particle(simulation_id, particle_id)
