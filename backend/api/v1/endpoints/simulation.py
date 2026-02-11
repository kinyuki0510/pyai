"""Simulation REST API endpoints."""

import uuid

from fastapi import APIRouter, Depends

from backend.dependencies import get_simulation_service
from backend.core.services.simulation_service import SimulationService
from backend.models.schemas.simulation import (
    SimulationCreate,
    SimulationDetailResponse,
    SimulationResponse,
    SimulationUpdate,
)

router = APIRouter(prefix="/simulations", tags=["simulations"])


@router.post("", response_model=SimulationResponse, status_code=201)
async def create_simulation(
    data: SimulationCreate,
    service: SimulationService = Depends(get_simulation_service),
) -> SimulationResponse:
    """Create a new simulation."""
    simulation = await service.create_simulation(data)
    return SimulationResponse.model_validate(simulation)


@router.get("", response_model=list[SimulationResponse])
async def list_simulations(
    service: SimulationService = Depends(get_simulation_service),
) -> list[SimulationResponse]:
    """List all simulations."""
    simulations = await service.list_simulations()
    return [SimulationResponse.model_validate(s) for s in simulations]


@router.get("/{simulation_id}", response_model=SimulationDetailResponse)
async def get_simulation(
    simulation_id: uuid.UUID,
    service: SimulationService = Depends(get_simulation_service),
) -> SimulationDetailResponse:
    """Get a simulation with its particles."""
    simulation = await service.get_simulation_with_particles(simulation_id)
    return SimulationDetailResponse.model_validate(simulation)


@router.put("/{simulation_id}", response_model=SimulationResponse)
async def update_simulation(
    simulation_id: uuid.UUID,
    data: SimulationUpdate,
    service: SimulationService = Depends(get_simulation_service),
) -> SimulationResponse:
    """Update simulation properties."""
    simulation = await service.update_simulation(simulation_id, data)
    return SimulationResponse.model_validate(simulation)


@router.delete("/{simulation_id}", status_code=204)
async def delete_simulation(
    simulation_id: uuid.UUID,
    service: SimulationService = Depends(get_simulation_service),
) -> None:
    """Delete a simulation."""
    await service.delete_simulation(simulation_id)


@router.post("/{simulation_id}/start", response_model=SimulationResponse)
async def start_simulation(
    simulation_id: uuid.UUID,
    service: SimulationService = Depends(get_simulation_service),
) -> SimulationResponse:
    """Start the simulation."""
    simulation = await service.start_simulation(simulation_id)
    return SimulationResponse.model_validate(simulation)


@router.post("/{simulation_id}/stop", response_model=SimulationResponse)
async def stop_simulation(
    simulation_id: uuid.UUID,
    service: SimulationService = Depends(get_simulation_service),
) -> SimulationResponse:
    """Stop the simulation and persist particle states."""
    simulation = await service.stop_simulation(simulation_id)
    return SimulationResponse.model_validate(simulation)
