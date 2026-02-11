"""Particle class for physics simulation.

Represents a single particle with position, velocity, and physical properties.
"""

import uuid
from dataclasses import dataclass, field

from backend.core.physics.vector import Vector2D


@dataclass
class Particle:
    """A particle in the physics simulation.

    Attributes:
        id: Unique identifier for the particle.
        position: Current position vector.
        velocity: Current velocity vector.
        charge: Electric charge (positive or negative).
        mass: Mass of the particle (must be positive).
        radius: Visual radius for rendering and collision detection.
        acceleration: Current acceleration (reset each frame).
    """

    id: uuid.UUID = field(default_factory=uuid.uuid4)
    position: Vector2D = field(default_factory=Vector2D.zero)
    velocity: Vector2D = field(default_factory=Vector2D.zero)
    charge: float = 1.0
    mass: float = 1.0
    radius: float = 10.0
    acceleration: Vector2D = field(default_factory=Vector2D.zero)

    def apply_force(self, force: Vector2D) -> None:
        """Accumulate a force to be applied this frame.

        Converts force to acceleration using F = ma, so a = F / m.

        Args:
            force: The force vector to apply.
        """
        self.acceleration = self.acceleration + force / self.mass

    def update(self, dt: float) -> None:
        """Update velocity and position using Euler integration.

        Args:
            dt: Time step in seconds.
        """
        self.velocity = self.velocity + self.acceleration * dt
        self.position = self.position + self.velocity * dt
        self.acceleration = Vector2D.zero()

    def reset_acceleration(self) -> None:
        """Reset acceleration to zero at the start of each frame."""
        self.acceleration = Vector2D.zero()
