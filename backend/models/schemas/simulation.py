"""Pydantic schemas for Simulation API endpoints.

Defines request/response models for the simulations REST API.
"""

import uuid
from datetime import datetime

from pydantic import BaseModel, Field

from backend.models.schemas.particle import ParticleResponse


class SimulationCreate(BaseModel):
    """Schema for creating a new simulation.

    Attributes:
        name: Human-readable simulation name.
        width: Canvas width in pixels.
        height: Canvas height in pixels.
    """

    name: str = Field(default="New Simulation", max_length=255, description="Simulation name")
    width: int = Field(default=800, ge=100, le=4000, description="Canvas width in pixels")
    height: int = Field(default=600, ge=100, le=4000, description="Canvas height in pixels")


class SimulationUpdate(BaseModel):
    """Schema for updating an existing simulation.

    All fields are optional; only provided fields are updated.
    """

    name: str | None = Field(default=None, max_length=255, description="New simulation name")
    width: int | None = Field(default=None, ge=100, le=4000, description="New canvas width")
    height: int | None = Field(default=None, ge=100, le=4000, description="New canvas height")


class SimulationResponse(BaseModel):
    """Schema for simulation API responses.

    Attributes:
        id: Unique identifier.
        name: Simulation name.
        width: Canvas width in pixels.
        height: Canvas height in pixels.
        is_running: Whether the simulation is active.
        created_at: Creation timestamp.
        updated_at: Last update timestamp.
    """

    model_config = {"from_attributes": True}

    id: uuid.UUID
    name: str
    width: int
    height: int
    is_running: bool
    created_at: datetime
    updated_at: datetime


class SimulationDetailResponse(SimulationResponse):
    """Extended simulation response including particles.

    Attributes:
        particles: List of particles in this simulation.
    """

    particles: list[ParticleResponse] = Field(default_factory=list)
