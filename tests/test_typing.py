"""Static typing of the public API.

The ``assert_type`` calls are checked by ``mypy --strict tests`` (see the CI
workflow); at runtime they are no-ops, so the asserts check the behaviour.
"""

from __future__ import annotations

from fractions import Fraction
from typing import assert_type

from vector_calculator import Scalar, Vector


def test_indexing_returns_a_component_and_slicing_a_tuple() -> None:
    v = Vector(1, 2, 3)
    assert_type(v[0], Scalar)
    assert_type(v[1:], tuple[Scalar, ...])
    assert v[0] == 1
    assert v[1:] == (2, 3)
    assert v[::-1] == (3, 2, 1)


def test_component_types() -> None:
    v = Vector(1, 2.5, Fraction(1, 2))
    assert_type(v.components, tuple[Scalar, ...])
    assert_type(list(v), list[Scalar])
    assert_type(v.dot(v), Scalar)
    assert_type(v.magnitude(), float)


def test_operators_are_typed() -> None:
    v = Vector(1, 2)
    assert_type(v + v, Vector)
    assert_type(v * Fraction(1, 2), Vector)
    assert_type(2 * v, Vector)
    assert_type(v / 2, Vector)
    assert_type(-v, Vector)
    assert_type(abs(v), float)
