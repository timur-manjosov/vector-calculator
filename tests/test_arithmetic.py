"""Operator overloading: addition, subtraction, scaling and negation."""

from __future__ import annotations

from fractions import Fraction
from typing import Any

import pytest

from vector_calculator import Vector


def test_addition_and_subtraction() -> None:
    assert Vector(1, 2) + Vector(3, 4) == Vector(4, 6)
    assert Vector(3, 4) - Vector(1, 2) == Vector(2, 2)


def test_scalar_multiplication_is_commutative() -> None:
    assert Vector(1, 2) * 3 == Vector(3, 6)
    assert 3 * Vector(1, 2) == Vector(3, 6)


def test_scalar_division() -> None:
    assert Vector(2, 4) / 2 == Vector(1, 2)


def test_negation() -> None:
    assert -Vector(1, -2) == Vector(-1, 2)


def test_operations_return_new_instances() -> None:
    v = Vector(1, 2)
    w = v + Vector(0, 0)
    assert w == v
    assert w is not v


@pytest.mark.parametrize("bad", ["x", None, [1, 2], Vector(1, 2)])
def test_multiplication_by_non_scalar_is_rejected(bad: Any) -> None:
    with pytest.raises(TypeError):
        _ = Vector(1, 2) * bad
    with pytest.raises(TypeError):
        _ = bad * Vector(1, 2)


@pytest.mark.parametrize("bad", ["x", None, [1, 2], Vector(1, 2)])
def test_division_by_non_scalar_is_rejected(bad: Any) -> None:
    with pytest.raises(TypeError):
        _ = Vector(1, 2) / bad


@pytest.mark.parametrize("bad", [5, "x", (1, 2)])
def test_adding_a_non_vector_is_rejected(bad: Any) -> None:
    with pytest.raises(TypeError):
        _ = Vector(1, 2) + bad
    with pytest.raises(TypeError):
        _ = Vector(1, 2) - bad


@pytest.mark.parametrize(
    "vector", [Vector(), Vector(0), Vector(1, 2), Vector(1.5, -2.5)]
)
@pytest.mark.parametrize("zero", [0, 0.0, -0.0, Fraction(0), False])
def test_division_by_zero_raises_in_every_dimension(vector: Vector, zero: Any) -> None:
    with pytest.raises(ZeroDivisionError):
        _ = vector / zero
