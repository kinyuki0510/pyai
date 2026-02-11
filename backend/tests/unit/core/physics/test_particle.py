"""Tests for the Particle class."""

from backend.core.physics.particle import Particle
from backend.core.physics.vector import Vector2D


def test_apply_force_updates_acceleration():
    p = Particle(mass=2.0)
    p.apply_force(Vector2D(4, 6))
    assert p.acceleration == Vector2D(2.0, 3.0)


def test_update_integrates_position():
    p = Particle(
        position=Vector2D(0, 0),
        velocity=Vector2D(10, 0),
    )
    p.update(dt=1.0)
    assert p.position == Vector2D(10.0, 0.0)


def test_update_resets_acceleration():
    p = Particle()
    p.apply_force(Vector2D(5, 5))
    p.update(dt=0.1)
    assert p.acceleration == Vector2D(0.0, 0.0)


def test_apply_force_accumulates():
    p = Particle(mass=1.0)
    p.apply_force(Vector2D(1, 0))
    p.apply_force(Vector2D(0, 2))
    assert p.acceleration == Vector2D(1.0, 2.0)
