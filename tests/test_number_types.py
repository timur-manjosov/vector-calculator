"""Validation of components and scalars, and support for real number types."""

from __future__ import annotations

from collections.abc import Iterable
from decimal import Decimal
from fractions import Fraction
from typing import Any

import pytest

from vector_calculator import Vector

# -- Rejected components -----------------------------------------------------


@pytest.mark.parametrize(
    "iterable",
    [[1, 2, 3], (1, 2, 3), range(3), Vector(1, 2), (x for x in (1, 2))],
)
def test_single_iterable_argument_points_to_from_iterable(iterable: Any) -> None:
    with pytest.raises(TypeError, match="from_iterable"):
        Vector(iterable)


@pytest.mark.parametrize(
    "components",
    [("a",), ("a", "b"), (1, "2"), (None,), (1j,), (Decimal(1),), (1, [2])],
)
def test_non_real_components_are_rejected(components: tuple[Any, ...]) -> None:
    with pytest.raises(TypeError, match="real number"):
        Vector(*components)


def test_string_concatenation_is_no_longer_possible() -> None:
    with pytest.raises(TypeError):
        Vector("a") + Vector("b")  # type: ignore[arg-type]


def test_error_message_names_the_offending_component() -> None:
    with pytest.raises(TypeError, match=r"str .2. at index 1"):
        Vector(1, "2")  # type: ignore[arg-type]


# -- from_iterable -------------------------------------------------------------


@pytest.mark.parametrize(
    "iterable",
    [[1, 2, 3], (1, 2, 3), range(1, 4), Vector(1, 2, 3), (x for x in (1, 2, 3))],
)
def test_from_iterable(iterable: Iterable[int]) -> None:
    v = Vector.from_iterable(iterable)
    assert v == Vector(1, 2, 3)
    assert type(v) is Vector
    hash(v)  # the result is hashable


def test_from_empty_iterable() -> None:
    assert Vector.from_iterable([]) == Vector()


def test_from_iterable_validates_components() -> None:
    with pytest.raises(TypeError, match="real number"):
        Vector.from_iterable("12")  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        Vector.from_iterable(5)  # type: ignore[arg-type]


def test_from_iterable_respects_subclasses() -> None:
    class Point(Vector):
        __slots__ = ()

    assert type(Point.from_iterable([1, 2])) is Point


# -- Real number types ---------------------------------------------------------


def test_fraction_scalars() -> None:
    half = Fraction(1, 2)
    assert Vector(1, 2) * half == Vector(half, 1)
    assert half * Vector(1, 2) == Vector(half, 1)
    assert Vector(1, 2) / half == Vector(2, 4)


def test_fraction_components_stay_exact() -> None:
    a = Vector(Fraction(1, 3), Fraction(2, 3))
    b = Vector(Fraction(2, 3), Fraction(1, 3))
    total = a + b
    assert total == Vector(1, 1)
    assert all(type(c) is Fraction for c in total)
    assert a.dot(b) == Fraction(4, 9)
    assert type(a.dot(b)) is Fraction
    assert (a * 3).components == (1, 2)


def test_geometric_operations_on_fractions_return_floats() -> None:
    v = Vector(Fraction(3), Fraction(4))
    assert v.magnitude() == 5.0
    assert v.normalize() == Vector(0.6, 0.8)
    assert all(type(c) is float for c in v.normalize())


def test_float_subclasses_and_bools_are_real_numbers() -> None:
    class Meters(float):
        pass

    assert Vector(Meters(1.5)) * 2 == Vector(3.0)
    # bool is a subclass of int, exactly as in Python itself.
    assert Vector(True, False) == Vector(1, 0)


@pytest.mark.parametrize("bad", [Decimal(2), 1j, "2"])
def test_non_real_scalars_are_rejected(bad: Any) -> None:
    with pytest.raises(TypeError):
        _ = Vector(1, 2) * bad
    with pytest.raises(TypeError):
        _ = bad * Vector(1, 2)
    with pytest.raises(TypeError):
        _ = Vector(1, 2) / bad
