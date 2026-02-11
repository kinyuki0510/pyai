"""Tests for the Vector2D class."""

import math

import pytest

from backend.core.physics.vector import Vector2D


def test_addition():
    assert Vector2D(1, 2) + Vector2D(3, 4) == Vector2D(4, 6)


def test_subtraction():
    assert Vector2D(5, 3) - Vector2D(2, 1) == Vector2D(3, 2)


def test_scalar_multiply():
    assert Vector2D(2, 3) * 2 == Vector2D(4, 6)
    assert 3 * Vector2D(1, 2) == Vector2D(3, 6)


def test_scalar_divide():
    assert Vector2D(4, 6) / 2 == Vector2D(2, 3)


def test_divide_by_zero():
    with pytest.raises(ZeroDivisionError):
        Vector2D(1, 2) / 0


def test_negate():
    assert -Vector2D(3, -4) == Vector2D(-3, 4)


def test_dot_product():
    assert Vector2D(1, 2).dot(Vector2D(3, 4)) == 11


def test_magnitude():
    assert Vector2D(3, 4).magnitude() == 5.0


def test_normalize():
    v = Vector2D(3, 4).normalize()
    assert abs(v.magnitude() - 1.0) < 1e-9


def test_normalize_zero_vector():
    assert Vector2D(0, 0).normalize() == Vector2D(0, 0)


def test_distance_to():
    assert Vector2D(0, 0).distance_to(Vector2D(3, 4)) == 5.0


def test_zero():
    assert Vector2D.zero() == Vector2D(0.0, 0.0)
