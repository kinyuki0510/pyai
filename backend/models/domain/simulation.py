"""Simulation domain model.

Pure Python dataclass representing a physics simulation in the business logic layer.
Independent of database or API concerns.
"""

import uuid
from dataclasses import dataclass, field
from datetime import datetime

from backend.models.domain.particle import ParticleDomain


@dataclass
class SimulationDomain:
    """Domain model for a physics simulation.

    Attributes:
        id: Unique identifier.
        name: Human-readable name.
        width: Canvas width in pixels.
        height: Canvas height in pixels.
        is_running: Whether the simulation is currently active.
        particles: List of particles in this simulation.
        created_at: Creation timestamp.
        updated_at: Last update timestamp.
    """

    id: uuid.UUID = field(default_factory=uuid.uuid4)
    name: str = "New Simulation"
    width: int = 800
    height: int = 600
    is_running: bool = False
    particles: list[ParticleDomain] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
