"""Magnitude, dot product, normalization, angle and projection."""

from __future__ import annotations

import math

import pytest

from vector_calculator import Vector


def test_magnitude() -> None:
    assert Vector(3, 4).magnitude() == 5.0
    assert abs(Vector(3, 4)) == 5.0
    assert Vector().magnitude() == 0.0


def test_dot_product() -> None:
    assert Vector(1, 2, 3).dot(Vector(4, 5, 6)) == 32
    # Perpendicular vectors have a dot product of zero.
    assert Vector(1, 0).dot(Vector(0, 1)) == 0


def test_normalize_returns_unit_vector() -> None:
    unit = Vector(3, 4).normalize()
    assert unit.magnitude() == pytest.approx(1.0)
    assert unit == Vector(0.6, 0.8)


def test_angle_between_perpendicular_and_parallel_vectors() -> None:
    assert Vector(1, 0).angle(Vector(0, 1)) == pytest.approx(math.pi / 2)
    assert Vector(1, 0).angle(Vector(2, 0)) == pytest.approx(0.0)
    assert Vector(1, 0).angle(Vector(-1, 0)) == pytest.approx(math.pi)


def test_angle_is_numerically_stable_for_identical_vectors() -> None:
    v = Vector(1, 1, 1)
    assert v.angle(v) == pytest.approx(0.0)


def test_projection() -> None:
    # Projecting onto an axis keeps only that component.
    assert Vector(3, 4).project_onto(Vector(1, 0)) == Vector(3, 0)
    assert Vector(2, 2).project_onto(Vector(0, 5)) == Vector(0, 2)
