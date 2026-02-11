"""Pydantic schemas for Particle API endpoints.

Defines request/response models for the particles REST API.
"""

import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class ParticleCreate(BaseModel):
    """Schema for creating a new particle.

    Attributes:
        position_x: Initial X position.
        position_y: Initial Y position.
        velocity_x: Initial X velocity.
        velocity_y: Initial Y velocity.
        charge: Electric charge.
        mass: Particle mass.
        radius: Visual radius.
    """

    position_x: float = Field(default=0.0, description="Initial X position")
    position_y: float = Field(default=0.0, description="Initial Y position")
    velocity_x: float = Field(default=0.0, description="Initial X velocity")
    velocity_y: float = Field(default=0.0, description="Initial Y velocity")
    charge: float = Field(default=1.0, description="Electric charge")
    mass: float = Field(default=1.0, gt=0, description="Particle mass (must be positive)")
    radius: float = Field(default=10.0, gt=0, description="Visual radius (must be positive)")


class ParticleUpdate(BaseModel):
    """Schema for updating an existing particle.

    All fields are optional; only provided fields are updated.
    """

    position_x: float | None = Field(default=None, description="New X position")
    position_y: float | None = Field(default=None, description="New Y position")
    velocity_x: float | None = Field(default=None, description="New X velocity")
    velocity_y: float | None = Field(default=None, description="New Y velocity")
    charge: float | None = Field(default=None, description="New electric charge")
    mass: float | None = Field(default=None, gt=0, description="New mass (must be positive)")
    radius: float | None = Field(default=None, gt=0, description="New radius (must be positive)")


class ParticleResponse(BaseModel):
    """Schema for particle API responses.

    Attributes:
        id: Unique identifier.
        simulation_id: Parent simulation ID.
        position_x: Current X position.
        position_y: Current Y position.
        velocity_x: Current X velocity.
        velocity_y: Current Y velocity.
        charge: Electric charge.
        mass: Particle mass.
        radius: Visual radius.
        created_at: Creation timestamp.
    """

    model_config = {"from_attributes": True}

    id: uuid.UUID
    simulation_id: uuid.UUID
    position_x: float
    position_y: float
    velocity_x: float
    velocity_y: float
    charge: float
    mass: float
    radius: float
    created_at: datetime
