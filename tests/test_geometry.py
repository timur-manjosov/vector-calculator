"""Magnitude, dot product, normalization, angle and projection."""

from __future__ import annotations

import math
from fractions import Fraction

import pytest

from vector_calculator import DimensionError, Vector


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


# -- cross -------------------------------------------------------------------


def test_cross_product_of_unit_axes() -> None:
    x, y, z = Vector(1, 0, 0), Vector(0, 1, 0), Vector(0, 0, 1)
    assert x.cross(y) == z
    assert y.cross(z) == x
    assert z.cross(x) == y
    assert y.cross(x) == -z


def test_cross_product_is_orthogonal_to_both_inputs() -> None:
    a, b = Vector(1, 2, 3), Vector(4, 5, 6)
    c = a.cross(b)
    assert c == Vector(-3, 6, -3)
    assert c.dot(a) == 0
    assert c.dot(b) == 0


def test_cross_product_of_parallel_vectors_is_zero() -> None:
    assert Vector(1, 2, 3).cross(Vector(2, 4, 6)) == Vector(0, 0, 0)


def test_cross_product_keeps_exact_types() -> None:
    c = Vector(Fraction(1, 2), 0, 0).cross(Vector(0, Fraction(1, 3), 0))
    assert c == Vector(0, 0, Fraction(1, 6))
    assert type(c[2]) is Fraction


@pytest.mark.parametrize(
    ("a", "b"),
    [
        (Vector(1, 0), Vector(0, 1)),
        (Vector(1, 0, 0, 0), Vector(0, 1, 0, 0)),
        (Vector(1, 0, 0), Vector(0, 1)),
        (Vector(), Vector()),
    ],
)
def test_cross_product_requires_three_dimensions(a: Vector, b: Vector) -> None:
    with pytest.raises(DimensionError, match="only defined for 3-dimensional"):
        a.cross(b)


# -- distance_to ---------------------------------------------------------------


def test_distance() -> None:
    assert Vector(1, 2).distance_to(Vector(4, 6)) == 5.0
    assert Vector(4, 6).distance_to(Vector(1, 2)) == 5.0
    assert Vector(1, 2).distance_to(Vector(1, 2)) == 0.0
    assert Vector().distance_to(Vector()) == 0.0
    assert Vector(Fraction(1, 2)).distance_to(Vector(0)) == 0.5


def test_distance_at_the_extremes_of_the_float_range() -> None:
    assert Vector(1e200, 0).distance_to(Vector(-1e200, 0)) == 2e200
    assert Vector(1e-300, 0).distance_to(Vector(0, 1e-300)) == pytest.approx(
        math.sqrt(2) * 1e-300
    )
    # The true distance is larger than the largest float.
    assert Vector(1e308, 0).distance_to(Vector(-1e308, 0)) == math.inf
