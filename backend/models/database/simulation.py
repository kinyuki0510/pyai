"""Simulation ORM model.

Represents a physics simulation instance in the database.
"""

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.db.base import Base, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from backend.models.database.particle import ParticleModel


class SimulationModel(UUIDMixin, TimestampMixin, Base):
    """ORM model for a physics simulation.

    Attributes:
        id: Unique identifier (UUID).
        name: Human-readable simulation name.
        width: Canvas width in pixels.
        height: Canvas height in pixels.
        is_running: Whether the simulation is currently running.
        created_at: Timestamp when the simulation was created.
        updated_at: Timestamp when the simulation was last updated.
        particles: List of particles in this simulation.
    """

    __tablename__ = "simulations"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    width: Mapped[int] = mapped_column(Integer, nullable=False, default=800)
    height: Mapped[int] = mapped_column(Integer, nullable=False, default=600)
    is_running: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    particles: Mapped[list["ParticleModel"]] = relationship(
        "ParticleModel",
        back_populates="simulation",
        cascade="all, delete-orphan",
    )
