"""State service.

Manages simulation state snapshots for saving and restoring
simulation progress.
"""

import uuid
from dataclasses import dataclass
from datetime import datetime

from backend.core.physics.engine import PhysicsEngine
from backend.core.physics.vector import Vector2D


@dataclass
class ParticleSnapshot:
    """Snapshot of a single particle's state.

    Attributes:
        id: Particle UUID.
        position_x: X position at snapshot time.
        position_y: Y position at snapshot time.
        velocity_x: X velocity at snapshot time.
        velocity_y: Y velocity at snapshot time.
    """

    id: uuid.UUID
    position_x: float
    position_y: float
    velocity_x: float
    velocity_y: float


@dataclass
class SimulationSnapshot:
    """Snapshot of an entire simulation state.

    Attributes:
        simulation_id: The simulation UUID.
        captured_at: When this snapshot was taken.
        particles: State of each particle at capture time.
    """

    simulation_id: uuid.UUID
    captured_at: datetime
    particles: list[ParticleSnapshot]


class StateService:
    """Service for capturing and restoring simulation state snapshots.

    Snapshots allow pausing and resuming simulations at any point.
    """

    def __init__(self) -> None:
        """Initialize the state service."""
        self._snapshots: dict[uuid.UUID, SimulationSnapshot] = {}

    def capture(
        self, simulation_id: uuid.UUID, engine: PhysicsEngine
    ) -> SimulationSnapshot:
        """Capture the current state of a running simulation.

        Args:
            simulation_id: The simulation UUID.
            engine: The physics engine to snapshot.

        Returns:
            The captured snapshot.
        """
        particles = [
            ParticleSnapshot(
                id=p.id,
                position_x=p.position.x,
                position_y=p.position.y,
                velocity_x=p.velocity.x,
                velocity_y=p.velocity.y,
            )
            for p in engine.particles
        ]
        snapshot = SimulationSnapshot(
            simulation_id=simulation_id,
            captured_at=datetime.utcnow(),
            particles=particles,
        )
        self._snapshots[simulation_id] = snapshot
        return snapshot

    def restore(
        self, simulation_id: uuid.UUID, engine: PhysicsEngine
    ) -> SimulationSnapshot | None:
        """Restore a previously captured snapshot into an engine.

        Only restores position and velocity; does not add or remove particles.

        Args:
            simulation_id: The simulation UUID.
            engine: The physics engine to restore state into.

        Returns:
            The restored snapshot, or None if no snapshot exists.
        """
        snapshot = self._snapshots.get(simulation_id)
        if snapshot is None:
            return None

        particle_map = {p.id: p for p in engine.particles}
        for snap_particle in snapshot.particles:
            engine_particle = particle_map.get(snap_particle.id)
            if engine_particle is not None:
                engine_particle.position = Vector2D(
                    snap_particle.position_x, snap_particle.position_y
                )
                engine_particle.velocity = Vector2D(
                    snap_particle.velocity_x, snap_particle.velocity_y
                )
        return snapshot

    def discard(self, simulation_id: uuid.UUID) -> None:
        """Discard a snapshot for a simulation.

        Args:
            simulation_id: The simulation UUID.
        """
        self._snapshots.pop(simulation_id, None)

    def has_snapshot(self, simulation_id: uuid.UUID) -> bool:
        """Check whether a snapshot exists for a simulation.

        Args:
            simulation_id: The simulation UUID.

        Returns:
            True if a snapshot exists, False otherwise.
        """
        return simulation_id in self._snapshots
