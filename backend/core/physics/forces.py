"""Force calculation functions for the physics simulation.

Implements Coulomb's law for magnetic-like particle interactions:
attractive for opposite charges, repulsive for same charges.
"""

from backend.core.physics.particle import Particle
from backend.core.physics.vector import Vector2D

# Coulomb constant (scaled for simulation units)
COULOMB_CONSTANT: float = 8.99e3

# Minimum distance to prevent division by zero and extreme forces
MIN_DISTANCE: float = 5.0


def calculate_coulomb_force(p1: Particle, p2: Particle) -> Vector2D:
    """Calculate the Coulomb force exerted on p1 by p2.

    Uses the inverse-square law: F = k * (q1 * q2) / r^2
    The direction is along the line connecting the two particles.
    Opposite charges attract, same charges repel.

    Args:
        p1: The particle experiencing the force.
        p2: The particle exerting the force.

    Returns:
        The force vector acting on p1.
    """
    displacement = p2.position - p1.position
    distance = max(displacement.magnitude(), MIN_DISTANCE)

    magnitude = COULOMB_CONSTANT * (p1.charge * p2.charge) / (distance**2)

    # Positive magnitude = repulsion (force points away from p2)
    # Negative magnitude = attraction (force points toward p2)
    direction = displacement.normalize()
    return direction * (-magnitude)


def calculate_cursor_force(
    particle: Particle,
    cursor_position: Vector2D,
    cursor_charge: float,
) -> Vector2D:
    """Calculate the force from the cursor magnet on a particle.

    Args:
        particle: The particle experiencing the force.
        cursor_position: The position of the cursor magnet.
        cursor_charge: The charge of the cursor magnet.

    Returns:
        The force vector acting on the particle from the cursor.
    """
    cursor = Particle(
        position=cursor_position,
        charge=cursor_charge,
        mass=1.0,
        radius=0.0,
    )
    return calculate_coulomb_force(particle, cursor)


def apply_boundary_force(
    particle: Particle,
    width: float,
    height: float,
    margin: float = 20.0,
) -> Vector2D:
    """Calculate a soft boundary force to keep particles within bounds.

    Applies a restoring force when particles approach the edge.

    Args:
        particle: The particle to apply boundaries to.
        width: Canvas width in pixels.
        height: Canvas height in pixels.
        margin: Distance from edge where force begins.

    Returns:
        The boundary force vector.
    """
    force = Vector2D.zero()
    strength = 500.0

    x, y = particle.position.x, particle.position.y

    if x < margin:
        force = force + Vector2D((margin - x) * strength / margin, 0.0)
    elif x > width - margin:
        force = force + Vector2D(-(x - (width - margin)) * strength / margin, 0.0)

    if y < margin:
        force = force + Vector2D(0.0, (margin - y) * strength / margin)
    elif y > height - margin:
        force = force + Vector2D(0.0, -(y - (height - margin)) * strength / margin)

    return force
