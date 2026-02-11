"""Physics simulation engine.

Manages the collection of particles and advances the simulation state
by calculating forces and updating positions each time step.
"""

import uuid
from dataclasses import dataclass, field

from backend.core.physics.forces import (
    apply_boundary_force,
    calculate_coulomb_force,
    calculate_cursor_force,
)
from backend.core.physics.particle import Particle
from backend.core.physics.vector import Vector2D

# Damping factor to simulate friction/energy loss (0 = full stop, 1 = no damping)
DAMPING: float = 0.98


@dataclass
class CursorMagnet:
    """Represents the cursor as an external magnetic source.

    Attributes:
        position: Current cursor position.
        charge: Magnetic charge of the cursor.
        active: Whether the cursor magnet is active.
    """

    position: Vector2D = field(default_factory=Vector2D.zero)
    charge: float = -1.0
    active: bool = False


class PhysicsEngine:
    """Simulation engine that manages particles and time stepping.

    Calculates inter-particle forces and cursor forces each frame,
    then integrates positions using Euler integration.
    """

    def __init__(self, width: float, height: float) -> None:
        """Initialize the physics engine.

        Args:
            width: Simulation area width in pixels.
            height: Simulation area height in pixels.
        """
        self._width = width
        self._height = height
        self._particles: dict[uuid.UUID, Particle] = {}
        self._cursor = CursorMagnet()

    @property
    def particles(self) -> list[Particle]:
        """Return all particles as a list.

        Returns:
            List of all particles in the simulation.
        """
        return list(self._particles.values())

    def add_particle(self, particle: Particle) -> None:
        """Add a particle to the simulation.

        Args:
            particle: The particle to add.
        """
        self._particles[particle.id] = particle

    def remove_particle(self, particle_id: uuid.UUID) -> None:
        """Remove a particle from the simulation.

        Args:
            particle_id: The UUID of the particle to remove.
        """
        self._particles.pop(particle_id, None)

    def update_cursor(self, position: Vector2D, charge: float, active: bool) -> None:
        """Update the cursor magnet state.

        Args:
            position: New cursor position.
            charge: New cursor charge value.
            active: Whether the cursor magnet is active.
        """
        self._cursor.position = position
        self._cursor.charge = charge
        self._cursor.active = active

    def step(self, dt: float) -> None:
        """Advance the simulation by one time step.

        Calculates all forces, applies them, then integrates positions.

        Args:
            dt: Time step in seconds.
        """
        particle_list = self.particles

        for particle in particle_list:
            # Inter-particle forces
            for other in particle_list:
                if other.id != particle.id:
                    force = calculate_coulomb_force(particle, other)
                    particle.apply_force(force)

            # Cursor magnet force
            if self._cursor.active:
                cursor_force = calculate_cursor_force(
                    particle,
                    self._cursor.position,
                    self._cursor.charge,
                )
                particle.apply_force(cursor_force)

            # Soft boundary force
            boundary_force = apply_boundary_force(particle, self._width, self._height)
            particle.apply_force(boundary_force)

        # Integrate and apply damping
        for particle in particle_list:
            particle.update(dt)
            particle.velocity = particle.velocity * DAMPING

    def clear(self) -> None:
        """Remove all particles from the simulation."""
        self._particles.clear()
