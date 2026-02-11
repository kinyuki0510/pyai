"""Particle ORM model.

Represents a single particle in a physics simulation.
"""

import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Float, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.db.base import Base, UUIDMixin

if TYPE_CHECKING:
    from backend.models.database.simulation import SimulationModel


class ParticleModel(UUIDMixin, Base):
    """ORM model for a particle in a physics simulation.

    Attributes:
        id: Unique identifier (UUID).
        simulation_id: Foreign key to the parent simulation.
        position_x: X coordinate of the particle's position.
        position_y: Y coordinate of the particle's position.
        velocity_x: X component of the particle's velocity.
        velocity_y: Y component of the particle's velocity.
        charge: Electric charge of the particle.
        mass: Mass of the particle.
        radius: Visual radius of the particle.
        created_at: Timestamp when the particle was created.
        simulation: Reference to the parent simulation.
    """

    __tablename__ = "particles"

    simulation_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("simulations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    position_x: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    position_y: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    velocity_x: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    velocity_y: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    charge: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)
    mass: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)
    radius: Mapped[float] = mapped_column(Float, nullable=False, default=10.0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    simulation: Mapped["SimulationModel"] = relationship(
        "SimulationModel",
        back_populates="particles",
    )
