"""Defined behaviour for ``nan`` and ``inf`` components.

The library follows IEEE 754 like ``float`` itself: non-finite components are
allowed and propagate through arithmetic. Operations that need a direction
(``normalize``, ``angle``, ``project_onto``) raise ``NonFiniteError`` instead
of returning ``nan`` silently.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from typing import Any

import pytest

from vector_calculator import NonFiniteError, Vector, VectorError

NAN = math.nan
INF = math.inf


def test_non_finite_components_are_allowed() -> None:
    v = Vector(NAN, INF, -INF)
    assert v.dimension == 3
    assert repr(v) == "Vector(nan, inf, -inf)"


def test_arithmetic_propagates_non_finite_values() -> None:
    assert Vector(INF, 1) + Vector(1, 1) == Vector(INF, 2)
    assert Vector(1e308, 0) * 10 == Vector(INF, 0)
    assert math.isnan((Vector(INF) - Vector(INF))[0])
    assert math.isnan(Vector(NAN, 1).dot(Vector(1, 1)))


def test_magnitude_follows_math_hypot() -> None:
    assert Vector(INF, 1).magnitude() == INF
    assert Vector(INF, NAN).magnitude() == INF  # inf wins, as in math.hypot
    assert math.isnan(Vector(NAN, 1).magnitude())


def test_nan_is_never_equal_not_even_to_itself() -> None:
    v = Vector(NAN, 1)
    assert v != v  # the point of the test: nan is not equal to itself
    assert Vector(math.nan) != Vector(math.nan)
    assert Vector(float("nan")) != Vector(float("nan"))


def test_infinities_compare_equal() -> None:
    assert Vector(INF, -INF) == Vector(INF, -INF)


DIRECTIONAL: list[Callable[[Vector, Vector], Any]] = [
    lambda a, b: b.normalize(),
    lambda a, b: a.angle(b),
    lambda a, b: b.angle(a),
    lambda a, b: a.project_onto(b),
    lambda a, b: b.project_onto(a),
]


@pytest.mark.parametrize("bad", [NAN, INF, -INF])
@pytest.mark.parametrize("operation", DIRECTIONAL)
def test_directional_operations_reject_non_finite_components(
    bad: float, operation: Callable[[Vector, Vector], Any]
) -> None:
    with pytest.raises(NonFiniteError, match="finite"):
        operation(Vector(1, 2), Vector(bad, 1))


def test_non_finite_error_is_a_vector_error_and_value_error() -> None:
    assert issubclass(NonFiniteError, VectorError)
    assert issubclass(NonFiniteError, ValueError)
