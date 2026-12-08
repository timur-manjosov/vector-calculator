"""Approximate comparison with :meth:`Vector.isclose`."""

from __future__ import annotations

import math

import pytest

from vector_calculator import DimensionMismatchError, Vector


def test_isclose_absorbs_rounding_errors_that_equality_reports() -> None:
    total = Vector(0.1) + Vector(0.2)
    assert total != Vector(0.3)
    assert total.isclose(Vector(0.3))


def test_isclose_defaults_match_math_isclose() -> None:
    assert Vector(1.0).isclose(Vector(1.0 + 1e-10))
    assert not Vector(1.0).isclose(Vector(1.0 + 1e-8))
    # Like math.isclose, nothing but zero is close to zero by default.
    assert not Vector(1e-10).isclose(Vector(0))
    assert Vector(1e-10).isclose(Vector(0), abs_tol=1e-9)


def test_isclose_compares_whole_vectors_not_single_components() -> None:
    # The second components differ completely, but relative to the length
    # of the vectors the difference is negligible.
    assert Vector(1, 1e-17).isclose(Vector(1, 0))
    assert not Vector(1, 1e-3).isclose(Vector(1, 0))


def test_isclose_tolerances() -> None:
    assert Vector(100, 0).isclose(Vector(101, 0), rel_tol=0.01)
    assert not Vector(100, 0).isclose(Vector(102, 0), rel_tol=0.01)
    assert Vector(100, 0).isclose(Vector(102, 0), abs_tol=2)


def test_isclose_is_symmetric() -> None:
    a, b = Vector(1, 2), Vector(1, 2.0000000019)
    assert a.isclose(b) == b.isclose(a)


def test_isclose_does_not_overflow_or_underflow() -> None:
    big = Vector(1.7e308, 1.7e308)
    assert big.isclose(Vector(1.7e308, 1.7e308 * (1 + 1e-12)))
    assert not big.isclose(Vector(-1.7e308, 1.7e308))
    tiny = Vector(5e-324, 0)
    assert tiny.isclose(Vector(5e-324, 0))
    assert not tiny.isclose(Vector(0, 5e-324))


def test_isclose_with_non_finite_components() -> None:
    assert Vector(math.inf, 1).isclose(Vector(math.inf, 1))
    assert not Vector(math.inf, 1).isclose(Vector(math.inf, 2))
    assert not Vector(math.inf).isclose(Vector(1e308))
    assert not Vector(math.nan).isclose(Vector(math.nan))


def test_isclose_rejects_negative_tolerances() -> None:
    with pytest.raises(ValueError, match="non-negative"):
        Vector(1).isclose(Vector(1), rel_tol=-1)
    with pytest.raises(ValueError, match="non-negative"):
        Vector(1).isclose(Vector(1), abs_tol=-1)


def test_isclose_requires_equal_dimensions() -> None:
    with pytest.raises(DimensionMismatchError):
        Vector(1).isclose(Vector(1, 0))
