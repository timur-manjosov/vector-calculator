"""Numerical robustness at the extremes of the floating-point range.

These are regression tests: intermediate results such as ``x * x`` used to
overflow to ``inf`` or underflow to ``0.0`` and ``acos`` lost all precision
near ``0`` and ``pi``.
"""

from __future__ import annotations

import math

import pytest

from vector_calculator import Vector

HALF_SQRT2 = math.sqrt(0.5)


# -- angle -------------------------------------------------------------------


def test_angle_of_opposite_huge_vectors_is_pi() -> None:
    a = Vector(1e200, 0)
    assert a.angle(-a) == pytest.approx(math.pi)


def test_tiny_angle_is_resolved() -> None:
    assert Vector(1, 0).angle(Vector(1, 1e-9)) == pytest.approx(1e-9, rel=1e-6)


def test_angle_close_to_pi_is_resolved() -> None:
    theta = Vector(1, 0).angle(Vector(-1, 1e-9))
    assert math.pi - theta == pytest.approx(1e-9, rel=1e-6)


def test_angle_of_tiny_vector_with_itself_is_zero() -> None:
    t = Vector(1e-200, 0)
    assert t.angle(t) == 0.0


def test_angle_between_subnormal_vectors() -> None:
    assert Vector(5e-324, 0).angle(Vector(0, 5e-324)) == pytest.approx(math.pi / 2)


def test_angle_between_huge_and_tiny_vectors() -> None:
    assert Vector(1e300, 1e300).angle(Vector(1e-300, 0)) == pytest.approx(math.pi / 4)


# -- project_onto ------------------------------------------------------------


def test_project_tiny_vector_onto_itself() -> None:
    t = Vector(1e-200, 0)
    assert t.project_onto(t) == t


def test_project_huge_vector_onto_itself() -> None:
    h = Vector(1e200, 0)
    assert h.project_onto(h) == h


def test_project_onto_tiny_vector() -> None:
    assert Vector(1, 1).project_onto(Vector(1e-300, 0)) == Vector(1, 0)


def test_project_onto_huge_vector() -> None:
    p = Vector(1, 0).project_onto(Vector(1e200, 1e200))
    assert p.components == pytest.approx((0.5, 0.5))


def test_project_near_max_float_vector_onto_diagonal() -> None:
    big = Vector(1.5e308, 1.5e308)
    p = big.project_onto(Vector(1, 1))
    assert p.components == pytest.approx(big.components)


def test_project_zero_vector() -> None:
    assert Vector(0, 0).project_onto(Vector(1e300, 1)) == Vector(0, 0)


# -- normalize ---------------------------------------------------------------


def test_normalize_near_max_float() -> None:
    unit = Vector(1.5e308, 1.5e308).normalize()
    assert unit.components == pytest.approx((HALF_SQRT2, HALF_SQRT2))


def test_normalize_subnormal() -> None:
    unit = Vector(5e-324, 5e-324).normalize()
    assert unit.components == pytest.approx((HALF_SQRT2, HALF_SQRT2))


def test_normalize_keeps_exact_results_for_ordinary_input() -> None:
    assert Vector(3, 4).normalize() == Vector(0.6, 0.8)
    assert Vector(0, -2).normalize() == Vector(0, -1)


# -- magnitude ---------------------------------------------------------------


def test_magnitude_does_not_overflow_in_intermediate_squares() -> None:
    assert Vector(1e200, 1e200).magnitude() == pytest.approx(math.sqrt(2) * 1e200)
    assert Vector(1e-200, 1e-200).magnitude() == pytest.approx(math.sqrt(2) * 1e-200)


def test_projection_that_truly_overflows_gives_inf_like_multiplication() -> None:
    # The exact projection has a first component of about 2.05e308, which is
    # larger than the largest float. Like ``1e308 * 10`` this yields ``inf``.
    big = Vector(1.7e308, 1.7e308)
    direction = Vector(math.cos(math.pi / 8), math.sin(math.pi / 8))
    p = big.project_onto(direction)
    assert p[0] == math.inf
    assert math.isfinite(p[1])


def test_projection_avoids_square_root_rounding() -> None:
    # Going through the unit vector (5, 5) / |(5, 5)| gives 0.9999999999999998.
    assert Vector(2, 0).project_onto(Vector(5, 5)) == Vector(1, 1)
    assert Vector(1, 2, 3).project_onto(Vector(2, 2, 2)) == Vector(2, 2, 2)
