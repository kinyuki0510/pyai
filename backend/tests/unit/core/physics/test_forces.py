"""Tests for force calculation functions."""

from backend.core.physics.forces import calculate_coulomb_force, calculate_cursor_force
from backend.core.physics.particle import Particle
from backend.core.physics.vector import Vector2D


def test_opposite_charges_attract():
    """Particles with opposite charges should be pulled toward each other."""
    p1 = Particle(position=Vector2D(0, 0), charge=1.0)
    p2 = Particle(position=Vector2D(100, 0), charge=-1.0)
    force = calculate_coulomb_force(p1, p2)
    # Force on p1 should point toward p2 (positive x direction)
    assert force.x > 0


def test_same_charges_repel():
    """Particles with same charges should push each other away."""
    p1 = Particle(position=Vector2D(0, 0), charge=1.0)
    p2 = Particle(position=Vector2D(100, 0), charge=1.0)
    force = calculate_coulomb_force(p1, p2)
    # Force on p1 should point away from p2 (negative x direction)
    assert force.x < 0


def test_force_magnitude_decreases_with_distance():
    """Force should decrease as particles move apart."""
    p_close = Particle(position=Vector2D(0, 0), charge=1.0)
    p_far = Particle(position=Vector2D(0, 0), charge=1.0)
    other_close = Particle(position=Vector2D(50, 0), charge=-1.0)
    other_far = Particle(position=Vector2D(200, 0), charge=-1.0)

    force_close = calculate_coulomb_force(p_close, other_close).magnitude()
    force_far = calculate_coulomb_force(p_far, other_far).magnitude()
    assert force_close > force_far


def test_cursor_force():
    particle = Particle(position=Vector2D(0, 0), charge=1.0)
    force = calculate_cursor_force(particle, Vector2D(100, 0), cursor_charge=-1.0)
    assert force.x > 0
