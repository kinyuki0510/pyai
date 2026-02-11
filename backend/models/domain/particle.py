"""Particle domain model.

Pure Python dataclass representing a particle in the business logic layer.
Independent of database or API concerns.
"""

import uuid
from dataclasses import dataclass, field

from backend.core.physics.vector import Vector2D


@dataclass
class ParticleDomain:
    """Domain model for a simulation particle.

    Attributes:
        id: Unique identifier.
        simulation_id: ID of the parent simulation.
        position: Current position.
        velocity: Current velocity.
        charge: Electric charge (positive = repel same, attract opposite).
        mass: Mass (must be positive).
        radius: Visual radius.
    """

    id: uuid.UUID = field(default_factory=uuid.uuid4)
    simulation_id: uuid.UUID = field(default_factory=uuid.uuid4)
    position: Vector2D = field(default_factory=Vector2D.zero)
    velocity: Vector2D = field(default_factory=Vector2D.zero)
    charge: float = 1.0
    mass: float = 1.0
    radius: float = 10.0
