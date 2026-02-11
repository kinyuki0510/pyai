"""Simulation service.

Orchestrates simulation lifecycle: creation, start/stop,
particle management, and physics engine integration.
"""

import uuid

from backend.config import settings
from backend.core.exceptions import MaxParticlesExceededError, NotFoundError, SimulationError
from backend.core.physics.engine import PhysicsEngine
from backend.core.physics.particle import Particle
from backend.core.physics.vector import Vector2D
from backend.db.repositories.particle import ParticleRepository
from backend.db.repositories.simulation import SimulationRepository
from backend.models.database.particle import ParticleModel
from backend.models.database.simulation import SimulationModel
from backend.models.schemas.particle import ParticleCreate, ParticleUpdate
from backend.models.schemas.simulation import SimulationCreate, SimulationUpdate


class SimulationService:
    """Service for managing physics simulations.

    Bridges the API layer with repositories and the physics engine.
    Active simulations maintain an in-memory PhysicsEngine instance.
    """

    def __init__(
        self,
        simulation_repo: SimulationRepository,
        particle_repo: ParticleRepository,
        engines: dict[uuid.UUID, PhysicsEngine] | None = None,
    ) -> None:
        """Initialize the simulation service.

        Args:
            simulation_repo: Repository for simulation persistence.
            particle_repo: Repository for particle persistence.
            engines: Shared engine registry (defaults to a new dict if None).
        """
        self._simulation_repo = simulation_repo
        self._particle_repo = particle_repo
        self._engines: dict[uuid.UUID, PhysicsEngine] = engines if engines is not None else {}

    async def create_simulation(self, data: SimulationCreate) -> SimulationModel:
        """Create a new simulation.

        Args:
            data: Simulation creation data.

        Returns:
            The created simulation model.
        """
        simulation = SimulationModel(
            name=data.name,
            width=data.width,
            height=data.height,
            is_running=False,
        )
        return await self._simulation_repo.create(simulation)

    async def get_simulation(self, simulation_id: uuid.UUID) -> SimulationModel:
        """Retrieve a simulation by ID.

        Args:
            simulation_id: The simulation UUID.

        Returns:
            The simulation model.

        Raises:
            NotFoundError: If the simulation does not exist.
        """
        simulation = await self._simulation_repo.get(simulation_id)
        if simulation is None:
            raise NotFoundError("Simulation", simulation_id)
        return simulation

    async def get_simulation_with_particles(
        self, simulation_id: uuid.UUID
    ) -> SimulationModel:
        """Retrieve a simulation with its particles.

        Args:
            simulation_id: The simulation UUID.

        Returns:
            The simulation model with particles loaded.

        Raises:
            NotFoundError: If the simulation does not exist.
        """
        simulation = await self._simulation_repo.get_with_particles(simulation_id)
        if simulation is None:
            raise NotFoundError("Simulation", simulation_id)
        return simulation

    async def list_simulations(self) -> list[SimulationModel]:
        """List all simulations.

        Returns:
            List of all simulation models.
        """
        return await self._simulation_repo.get_all()

    async def update_simulation(
        self, simulation_id: uuid.UUID, data: SimulationUpdate
    ) -> SimulationModel:
        """Update simulation properties.

        Args:
            simulation_id: The simulation UUID.
            data: Fields to update.

        Returns:
            The updated simulation model.

        Raises:
            NotFoundError: If the simulation does not exist.
        """
        simulation = await self.get_simulation(simulation_id)
        if data.name is not None:
            simulation.name = data.name
        if data.width is not None:
            simulation.width = data.width
        if data.height is not None:
            simulation.height = data.height
        return await self._simulation_repo.update(simulation)

    async def delete_simulation(self, simulation_id: uuid.UUID) -> None:
        """Delete a simulation and all its particles.

        Args:
            simulation_id: The simulation UUID.

        Raises:
            NotFoundError: If the simulation does not exist.
        """
        simulation = await self.get_simulation(simulation_id)
        self._engines.pop(simulation_id, None)
        await self._simulation_repo.delete(simulation)

    async def start_simulation(self, simulation_id: uuid.UUID) -> SimulationModel:
        """Start a simulation, loading particles into the physics engine.

        Args:
            simulation_id: The simulation UUID.

        Returns:
            The updated simulation model.

        Raises:
            NotFoundError: If the simulation does not exist.
            SimulationError: If the simulation is already running.
        """
        simulation = await self.get_simulation_with_particles(simulation_id)
        if simulation.is_running:
            raise SimulationError(f"Simulation '{simulation_id}' is already running.")

        engine = PhysicsEngine(float(simulation.width), float(simulation.height))
        for p in simulation.particles:
            engine.add_particle(
                Particle(
                    id=p.id,
                    position=Vector2D(p.position_x, p.position_y),
                    velocity=Vector2D(p.velocity_x, p.velocity_y),
                    charge=p.charge,
                    mass=p.mass,
                    radius=p.radius,
                )
            )
        self._engines[simulation_id] = engine

        simulation.is_running = True
        return await self._simulation_repo.update(simulation)

    async def stop_simulation(self, simulation_id: uuid.UUID) -> SimulationModel:
        """Stop a simulation and persist the current particle states.

        Args:
            simulation_id: The simulation UUID.

        Returns:
            The updated simulation model.

        Raises:
            NotFoundError: If the simulation does not exist.
            SimulationError: If the simulation is not running.
        """
        simulation = await self.get_simulation(simulation_id)
        if not simulation.is_running:
            raise SimulationError(f"Simulation '{simulation_id}' is not running.")

        engine = self._engines.pop(simulation_id, None)
        if engine is not None:
            await self._sync_particles_to_db(simulation_id, engine)

        simulation.is_running = False
        return await self._simulation_repo.update(simulation)

    async def add_particle(
        self, simulation_id: uuid.UUID, data: ParticleCreate
    ) -> ParticleModel:
        """Add a particle to a simulation.

        Args:
            simulation_id: The simulation UUID.
            data: Particle creation data.

        Returns:
            The created particle model.

        Raises:
            NotFoundError: If the simulation does not exist.
            MaxParticlesExceededError: If the particle limit is reached.
        """
        simulation = await self.get_simulation_with_particles(simulation_id)
        current_count = len(simulation.particles)
        if current_count >= settings.max_particles:
            raise MaxParticlesExceededError(current_count, settings.max_particles)

        particle = ParticleModel(
            simulation_id=simulation_id,
            position_x=data.position_x,
            position_y=data.position_y,
            velocity_x=data.velocity_x,
            velocity_y=data.velocity_y,
            charge=data.charge,
            mass=data.mass,
            radius=data.radius,
        )
        created = await self._particle_repo.create(particle)

        # Sync to live engine if running
        engine = self._engines.get(simulation_id)
        if engine is not None:
            engine.add_particle(
                Particle(
                    id=created.id,
                    position=Vector2D(created.position_x, created.position_y),
                    velocity=Vector2D(created.velocity_x, created.velocity_y),
                    charge=created.charge,
                    mass=created.mass,
                    radius=created.radius,
                )
            )
        return created

    async def update_particle(
        self,
        simulation_id: uuid.UUID,
        particle_id: uuid.UUID,
        data: ParticleUpdate,
    ) -> ParticleModel:
        """Update a particle's properties.

        Args:
            simulation_id: The simulation UUID.
            particle_id: The particle UUID.
            data: Fields to update.

        Returns:
            The updated particle model.

        Raises:
            NotFoundError: If the simulation or particle does not exist.
        """
        await self.get_simulation(simulation_id)
        particle = await self._particle_repo.get(particle_id)
        if particle is None or particle.simulation_id != simulation_id:
            raise NotFoundError("Particle", particle_id)

        if data.position_x is not None:
            particle.position_x = data.position_x
        if data.position_y is not None:
            particle.position_y = data.position_y
        if data.velocity_x is not None:
            particle.velocity_x = data.velocity_x
        if data.velocity_y is not None:
            particle.velocity_y = data.velocity_y
        if data.charge is not None:
            particle.charge = data.charge
        if data.mass is not None:
            particle.mass = data.mass
        if data.radius is not None:
            particle.radius = data.radius

        return await self._particle_repo.update(particle)

    async def delete_particle(
        self, simulation_id: uuid.UUID, particle_id: uuid.UUID
    ) -> None:
        """Delete a particle from a simulation.

        Args:
            simulation_id: The simulation UUID.
            particle_id: The particle UUID.

        Raises:
            NotFoundError: If the simulation or particle does not exist.
        """
        await self.get_simulation(simulation_id)
        particle = await self._particle_repo.get(particle_id)
        if particle is None or particle.simulation_id != simulation_id:
            raise NotFoundError("Particle", particle_id)

        engine = self._engines.get(simulation_id)
        if engine is not None:
            engine.remove_particle(particle_id)

        await self._particle_repo.delete(particle)

    def get_engine(self, simulation_id: uuid.UUID) -> PhysicsEngine | None:
        """Get the live physics engine for a simulation.

        Args:
            simulation_id: The simulation UUID.

        Returns:
            The PhysicsEngine instance, or None if not running.
        """
        return self._engines.get(simulation_id)

    async def _sync_particles_to_db(
        self, simulation_id: uuid.UUID, engine: PhysicsEngine
    ) -> None:
        """Persist current particle positions from engine to database.

        Args:
            simulation_id: The simulation UUID.
            engine: The physics engine with current particle states.
        """
        db_particles = await self._particle_repo.get_by_simulation(simulation_id)
        particle_map = {p.id: p for p in engine.particles}

        for db_particle in db_particles:
            engine_particle = particle_map.get(db_particle.id)
            if engine_particle is not None:
                db_particle.position_x = engine_particle.position.x
                db_particle.position_y = engine_particle.position.y
                db_particle.velocity_x = engine_particle.velocity.x
                db_particle.velocity_y = engine_particle.velocity.y
                await self._particle_repo.update(db_particle)
