"""Tests for the PhysicsEngine."""

import uuid

from backend.core.physics.engine import PhysicsEngine
from backend.core.physics.particle import Particle
from backend.core.physics.vector import Vector2D


def test_add_and_remove_particle():
    engine = PhysicsEngine(800, 600)
    p = Particle()
    engine.add_particle(p)
    assert len(engine.particles) == 1
    engine.remove_particle(p.id)
    assert len(engine.particles) == 0


def test_step_moves_particles():
    engine = PhysicsEngine(800, 600)
    p = Particle(
        position=Vector2D(400, 300),
        velocity=Vector2D(10, 0),
    )
    engine.add_particle(p)
    engine.step(dt=1.0)
    # Particle should have moved (velocity + forces)
    assert engine.particles[0].position.x != 400


def test_cursor_affects_particles():
    engine = PhysicsEngine(800, 600)
    p = Particle(position=Vector2D(0, 0), charge=1.0)
    engine.add_particle(p)
    engine.update_cursor(Vector2D(100, 0), charge=-1.0, active=True)
    engine.step(dt=0.016)
    # Should be attracted toward cursor (positive x)
    assert engine.particles[0].velocity.x > 0


def test_clear():
    engine = PhysicsEngine(800, 600)
    engine.add_particle(Particle())
    engine.add_particle(Particle())
    engine.clear()
    assert len(engine.particles) == 0
