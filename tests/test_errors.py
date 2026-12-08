"""The error hierarchy and the errors raised by the vector operations."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import pytest

from vector_calculator import (
    DimensionError,
    DimensionMismatchError,
    Vector,
    VectorError,
    ZeroVectorError,
)

BINARY_OPERATIONS: list[Callable[[Vector, Vector], Any]] = [
    lambda a, b: a + b,
    lambda a, b: a - b,
    lambda a, b: a.dot(b),
    lambda a, b: a.angle(b),
    lambda a, b: a.project_onto(b),
    lambda a, b: a.distance_to(b),
    lambda a, b: a.isclose(b),
]


@pytest.mark.parametrize("operation", BINARY_OPERATIONS)
def test_dimension_mismatch_raises(operation: Callable[[Vector, Vector], Any]) -> None:
    with pytest.raises(DimensionMismatchError) as info:
        operation(Vector(1, 2), Vector(1, 2, 3))
    assert info.value.left == 2
    assert info.value.right == 3


def test_normalize_zero_vector_raises() -> None:
    with pytest.raises(ZeroVectorError):
        Vector(0, 0).normalize()


@pytest.mark.parametrize(
    "pair", [(Vector(0, 0), Vector(1, 0)), (Vector(1, 0), Vector(0, 0))]
)
def test_angle_with_zero_vector_raises(pair: tuple[Vector, Vector]) -> None:
    with pytest.raises(ZeroVectorError):
        pair[0].angle(pair[1])


def test_project_onto_zero_vector_raises() -> None:
    with pytest.raises(ZeroVectorError):
        Vector(1, 2).project_onto(Vector(0, 0))


def test_package_errors_share_a_common_base() -> None:
    # Backwards compatible with the previous ValueError-based API.
    assert issubclass(DimensionMismatchError, VectorError)
    assert issubclass(ZeroVectorError, VectorError)
    assert issubclass(VectorError, Exception)
    assert issubclass(DimensionMismatchError, ValueError)
    assert issubclass(ZeroVectorError, ValueError)


def test_dimension_errors_share_a_base() -> None:
    assert issubclass(DimensionMismatchError, DimensionError)
    assert issubclass(DimensionError, VectorError)
    assert issubclass(DimensionError, ValueError)
