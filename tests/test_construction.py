"""Construction, inspection and the sequence/equality protocols."""

from __future__ import annotations

import pytest

from vector_calculator import Vector


def test_components_and_dimension() -> None:
    v = Vector(1, 2, 3)
    assert v.components == (1, 2, 3)
    assert v.dimension == 3
    assert len(v) == 3


def test_zero_dimensional_vector_is_allowed() -> None:
    v = Vector()
    assert v.dimension == 0
    assert v.components == ()


def test_repr_roundtrips_through_eval() -> None:
    v = Vector(3, 4)
    assert repr(v) == "Vector(3, 4)"
    assert eval(repr(v)) == v  # noqa: S307 - trusted input in a test


def test_is_immutable() -> None:
    v = Vector(1, 2)
    with pytest.raises(AttributeError):
        v.components = (9, 9)  # type: ignore[misc]
    with pytest.raises(AttributeError):
        v.extra = 1  # type: ignore[attr-defined]


def test_iteration_and_indexing() -> None:
    v = Vector(5, 6, 7)
    assert list(v) == [5, 6, 7]
    assert v[0] == 5
    assert v[-1] == 7
    with pytest.raises(IndexError):
        v[3]


def test_equality_and_hashing() -> None:
    assert Vector(1, 2) == Vector(1, 2)
    assert Vector(1, 2) != Vector(1, 3)
    assert Vector(1, 2) != Vector(1, 2, 0)
    assert Vector(1, 2) != (1, 2)  # a tuple is not a Vector
    assert hash(Vector(1, 2)) == hash(Vector(1, 2))
    assert {Vector(1, 2), Vector(1, 2)} == {Vector(1, 2)}


def test_int_and_float_components_compare_equal() -> None:
    assert Vector(1, 2) == Vector(1.0, 2.0)
    assert hash(Vector(1, 2)) == hash(Vector(1.0, 2.0))


def test_bool_is_false_only_for_zero_vector() -> None:
    assert not Vector(0, 0)
    assert not Vector()
    assert Vector(0, 1)
