"""Property-based tests for invariants of the vector operations.

Hypothesis generates many vectors, including very large, very small and
subnormal components, and checks that mathematical invariants hold within a
tolerance that reflects floating-point rounding.
"""

from __future__ import annotations

import math
from fractions import Fraction

import pytest
from hypothesis import assume, given
from hypothesis import strategies as st

from vector_calculator import Scalar, Vector
from vector_calculator.cli import format_vector, parse_vector

# Any finite float, from subnormal numbers up to the largest float.
any_finite = st.floats(allow_nan=False, allow_infinity=False)
# Floats whose products and sums stay finite, for checks that compute them.
moderate = st.floats(min_value=-1e100, max_value=1e100, allow_nan=False).filter(
    lambda x: x == 0 or abs(x) > 1e-100
)
dimensions = st.integers(min_value=1, max_value=6)


@st.composite
def vectors(
    draw: st.DrawFn,
    elements: st.SearchStrategy[Scalar] = any_finite,
    dim: int | None = None,
) -> Vector:
    n = draw(dimensions) if dim is None else dim
    return Vector.from_iterable(draw(st.lists(elements, min_size=n, max_size=n)))


@st.composite
def vector_pairs(
    draw: st.DrawFn, elements: st.SearchStrategy[Scalar] = any_finite
) -> tuple[Vector, Vector]:
    n = draw(dimensions)
    return draw(vectors(elements, n)), draw(vectors(elements, n))


@st.composite
def nonzero_pairs(
    draw: st.DrawFn, elements: st.SearchStrategy[Scalar] = any_finite
) -> tuple[Vector, Vector]:
    a, b = draw(vector_pairs(elements))
    assume(a and b)
    return a, b


nonzero = vectors().filter(bool)

# -- normalize ---------------------------------------------------------------


@given(nonzero)
def test_normalized_vector_has_unit_length(v: Vector) -> None:
    assert v.normalize().magnitude() == pytest.approx(1.0, rel=1e-14)


@given(nonzero)
def test_normalized_vector_keeps_the_direction(v: Vector) -> None:
    assert v.normalize().angle(v) == pytest.approx(0.0, abs=1e-14)


# -- angle -------------------------------------------------------------------


@given(nonzero_pairs())
def test_angle_lies_between_zero_and_pi(pair: tuple[Vector, Vector]) -> None:
    a, b = pair
    assert 0.0 <= a.angle(b) <= math.pi


@given(nonzero_pairs())
def test_angle_is_symmetric(pair: tuple[Vector, Vector]) -> None:
    a, b = pair
    assert a.angle(b) == b.angle(a)


@given(nonzero)
def test_angle_to_itself_is_zero_and_to_its_opposite_pi(v: Vector) -> None:
    assert v.angle(v) == 0.0
    assert v.angle(-v) == math.pi


@given(nonzero_pairs(), st.floats(min_value=1e-100, max_value=1e100))
def test_angle_does_not_depend_on_length(
    pair: tuple[Vector, Vector], factor: float
) -> None:
    a, b = pair
    scaled = a * factor
    assume(scaled and all(map(math.isfinite, scaled)))
    assert scaled.angle(b) == pytest.approx(a.angle(b), abs=1e-6)


# -- project_onto ------------------------------------------------------------


@given(nonzero_pairs(moderate))
def test_rest_of_projection_is_orthogonal(pair: tuple[Vector, Vector]) -> None:
    a, b = pair
    rest = a - a.project_onto(b)
    # Relative to the size of the inputs, the rest has no component along b.
    assert abs(float(rest.dot(b))) <= 1e-12 * a.magnitude() * b.magnitude()


@given(nonzero_pairs())
def test_projection_is_never_longer_than_the_vector(
    pair: tuple[Vector, Vector],
) -> None:
    a, b = pair
    assert a.project_onto(b).magnitude() <= a.magnitude() * (1 + 1e-14)


@given(nonzero_pairs(moderate))
def test_projecting_twice_changes_nothing(pair: tuple[Vector, Vector]) -> None:
    a, b = pair
    once = a.project_onto(b)
    assert once.project_onto(b).isclose(once, rel_tol=1e-12, abs_tol=1e-300)


# -- dot, cross, distance ----------------------------------------------------


@given(vector_pairs(moderate))
def test_cauchy_schwarz_inequality(pair: tuple[Vector, Vector]) -> None:
    a, b = pair
    assert abs(float(a.dot(b))) <= a.magnitude() * b.magnitude() * (1 + 1e-12)


ints = st.integers(min_value=-(10**6), max_value=10**6)


@given(vectors(ints, 3), vectors(ints, 3))
def test_cross_product_is_exactly_orthogonal_for_integers(a: Vector, b: Vector) -> None:
    c = a.cross(b)
    assert c.dot(a) == 0
    assert c.dot(b) == 0
    assert b.cross(a) == -c


@given(vector_pairs(moderate))
def test_distance_is_symmetric_and_zero_only_to_itself(
    pair: tuple[Vector, Vector],
) -> None:
    a, b = pair
    assert a.distance_to(b) == b.distance_to(a)
    assert a.distance_to(a) == 0.0
    assert a.distance_to(b) == pytest.approx((a - b).magnitude())


@given(vector_pairs(moderate), st.data())
def test_triangle_inequality(pair: tuple[Vector, Vector], data: st.DataObject) -> None:
    a, b = pair
    c = data.draw(vectors(moderate, a.dimension))
    assert a.distance_to(c) <= (a.distance_to(b) + b.distance_to(c)) * (1 + 1e-12)


# -- arithmetic, equality, isclose -------------------------------------------


@given(vector_pairs())
def test_addition_is_commutative(pair: tuple[Vector, Vector]) -> None:
    a, b = pair
    assert a + b == b + a


fractions = st.fractions(max_denominator=1000)


@given(vectors(fractions, 3), vectors(fractions, 3), fractions.filter(bool))
def test_fraction_arithmetic_is_exact(a: Vector, b: Vector, k: Fraction) -> None:
    assert (a + b) - b == a
    assert (a * k) / k == a


@given(vectors(st.integers(min_value=-(2**53), max_value=2**53)))
def test_equal_vectors_have_equal_hashes(v: Vector) -> None:
    as_floats = Vector.from_iterable(float(c) for c in v)
    assert v == as_floats
    assert hash(v) == hash(as_floats)


@given(vector_pairs())
def test_isclose_is_reflexive_and_symmetric(pair: tuple[Vector, Vector]) -> None:
    a, b = pair
    assert a.isclose(a)
    assert a.isclose(b) == b.isclose(a)


@given(vectors())
def test_repr_and_cli_format_round_trip(v: Vector) -> None:
    assert eval(repr(v)) == v
    assert parse_vector(format_vector(v)) == v
