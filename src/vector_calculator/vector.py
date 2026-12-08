"""An immutable, n-dimensional Euclidean vector.

The :class:`Vector` class supports vectors of any dimension and implements the
fundamental operations of linear algebra through Python's operator and
sequence protocols, so vectors behave like the numbers and sequences users
already know.
"""

from __future__ import annotations

import math
import numbers
import reprlib
from collections.abc import Iterable, Iterator
from fractions import Fraction
from typing import Self, SupportsIndex, cast, overload

from vector_calculator.exceptions import (
    DimensionError,
    DimensionMismatchError,
    NonFiniteError,
    ZeroVectorError,
)

__all__ = ["Scalar", "Vector"]

# The static type of a component or scalar. At runtime, every component and
# scalar is checked against ``numbers.Real`` instead, which also admits
# third-party real types that register themselves with the numeric tower.
# Static type checkers do not support ``numbers.Real`` (int and float are not
# subclasses of it), so the alias names the standard library's real types.
type Scalar = int | float | Fraction


class Vector:
    """An immutable Euclidean vector with an arbitrary number of components.

    A vector is hashable and compares by value, so it can be used as a
    dictionary key or stored in a set. Every operation that produces a vector
    returns a *new* instance; existing vectors are never mutated.

    Parameters
    ----------
    *components : int, float or fractions.Fraction
        The components of the vector, passed as separate arguments. Any
        instance of :class:`numbers.Real` is accepted. The number of
        components defines the vector's :attr:`dimension`; zero components
        give the zero-dimensional vector.

    Raises
    ------
    TypeError
        If a component is not a real number, for example a string, a complex
        number or a :class:`decimal.Decimal`. Passing a single list or other
        iterable raises a ``TypeError`` that points to :meth:`from_iterable`.

    See Also
    --------
    from_iterable : Create a vector from a list, tuple or other iterable.

    Notes
    -----
    Arithmetic (``+``, ``-``, ``*``, ``/``, :meth:`dot`, :meth:`cross`) keeps
    the component types, so integers and fractions stay exact. Operations
    that involve lengths or directions (:meth:`magnitude`, :meth:`normalize`,
    :meth:`angle`, :meth:`project_onto`, :meth:`distance_to`) compute with
    floats.

    ``nan`` and ``inf`` components are allowed and propagate through
    arithmetic as in IEEE 754. Operations that need a direction raise
    :class:`~vector_calculator.NonFiniteError` for them.

    Examples
    --------
    >>> v = Vector(3, 4)
    >>> v + Vector(1, 2)
    Vector(4, 6)
    >>> abs(v)
    5.0
    >>> v == Vector(3, 4)
    True
    >>> Vector([1, 2])
    Traceback (most recent call last):
        ...
    TypeError: Vector() takes the components as separate arguments, got a \
single list. Use Vector.from_iterable(values) or Vector(*values) instead.
    """

    __slots__ = ("_components",)

    def __init__(self, *components: Scalar) -> None:
        for index, component in enumerate(components):
            if not isinstance(component, numbers.Real):
                raise TypeError(_invalid_component_message(components, index))
        # ``*components`` is already an immutable tuple, so no defensive copy
        # is needed -- this is what makes the instance safely immutable.
        self._components: tuple[Scalar, ...] = components

    @classmethod
    def from_iterable(cls, values: Iterable[Scalar]) -> Self:
        """Create a vector from an iterable of components.

        Parameters
        ----------
        values : iterable of int, float or fractions.Fraction
            The components, for example a list, a tuple, a generator or
            another vector.

        Returns
        -------
        Vector
            A new vector with the given components.

        Raises
        ------
        TypeError
            If ``values`` is not iterable or a component is not a real number.

        Examples
        --------
        >>> Vector.from_iterable([1, 2, 3])
        Vector(1, 2, 3)
        >>> Vector.from_iterable(x * x for x in range(4))
        Vector(0, 1, 4, 9)
        """
        return cls(*values)

    # -- Inspection ---------------------------------------------------------

    @property
    def components(self) -> tuple[Scalar, ...]:
        """The components as an immutable tuple.

        Examples
        --------
        >>> Vector(1, 2.5).components
        (1, 2.5)
        """
        return self._components

    @property
    def dimension(self) -> int:
        """The number of components, also available as ``len(v)``.

        Examples
        --------
        >>> Vector(1, 2, 3).dimension
        3
        """
        return len(self._components)

    def __repr__(self) -> str:
        """Return ``Vector(c1, c2, ...)``, which recreates the vector via eval."""
        inner = ", ".join(repr(component) for component in self._components)
        return f"Vector({inner})"

    # -- Sequence protocol --------------------------------------------------

    def __len__(self) -> int:
        """Return the number of components, the same as :attr:`dimension`."""
        return len(self._components)

    def __iter__(self) -> Iterator[Scalar]:
        """Iterate over the components."""
        return iter(self._components)

    @overload
    def __getitem__(self, index: SupportsIndex) -> Scalar: ...

    @overload
    def __getitem__(self, index: slice) -> tuple[Scalar, ...]: ...

    def __getitem__(self, index: SupportsIndex | slice) -> Scalar | tuple[Scalar, ...]:
        """Return a component, or a tuple of components for a slice.

        Examples
        --------
        >>> v = Vector(5, 6, 7)
        >>> v[0], v[-1]
        (5, 7)
        >>> v[1:]
        (6, 7)
        """
        return self._components[index]

    # -- Equality / hashing -------------------------------------------------

    def __eq__(self, other: object) -> bool:
        """Compare component by component.

        Vectors of different dimensions are never equal. As with floats, a
        vector containing ``nan`` is not equal to any vector, not even to
        itself. Use :meth:`isclose` to compare results of floating-point
        computations.

        Examples
        --------
        >>> Vector(1, 2) == Vector(1.0, 2.0)
        True
        >>> Vector(0.1) + Vector(0.2) == Vector(0.3)
        False
        """
        if not isinstance(other, Vector):
            return NotImplemented
        # Compare component by component instead of comparing the tuples:
        # tuple equality treats a nan as equal to itself when it is the very
        # same object, which would make the result depend on object identity.
        return self.dimension == other.dimension and all(
            a == b for a, b in zip(self._components, other._components, strict=True)
        )

    def __hash__(self) -> int:
        """Hash the components, so equal vectors have equal hashes."""
        return hash(self._components)

    def __bool__(self) -> bool:
        """Return ``False`` for a zero vector and ``True`` otherwise.

        Examples
        --------
        >>> bool(Vector(0, 0)), bool(Vector(0, 1))
        (False, True)
        """
        return any(self._components)

    # -- Arithmetic ---------------------------------------------------------

    def __add__(self, other: Vector) -> Vector:
        """Add two vectors of the same dimension component by component.

        Raises
        ------
        DimensionMismatchError
            If the vectors differ in dimension.
        """
        if not isinstance(other, Vector):
            return NotImplemented
        self._check_same_dimension(other)
        return Vector(
            *(a + b for a, b in zip(self._components, other._components, strict=True))
        )

    def __sub__(self, other: Vector) -> Vector:
        """Subtract two vectors of the same dimension component by component.

        Raises
        ------
        DimensionMismatchError
            If the vectors differ in dimension.
        """
        if not isinstance(other, Vector):
            return NotImplemented
        self._check_same_dimension(other)
        return Vector(
            *(a - b for a, b in zip(self._components, other._components, strict=True))
        )

    def __mul__(self, scalar: Scalar) -> Vector:
        """Multiply every component by a real number (``v * 2`` or ``2 * v``).

        Examples
        --------
        >>> from fractions import Fraction
        >>> Vector(1, 2) * Fraction(1, 2)
        Vector(Fraction(1, 2), Fraction(1, 1))
        """
        if not isinstance(scalar, numbers.Real):
            return NotImplemented
        return Vector(*(component * scalar for component in self._components))

    # Scalar multiplication is commutative: ``2 * v`` reuses ``v * 2``.
    __rmul__ = __mul__

    def __truediv__(self, scalar: Scalar) -> Vector:
        """Divide every component by a real number.

        Raises
        ------
        ZeroDivisionError
            If ``scalar`` is zero, in every dimension.

        Examples
        --------
        >>> Vector(2, 4) / 2
        Vector(1.0, 2.0)
        """
        if not isinstance(scalar, numbers.Real):
            return NotImplemented
        # Checked explicitly so that the zero-dimensional vector, which has no
        # component to divide, behaves like every other vector.
        if scalar == 0:
            raise ZeroDivisionError("Cannot divide a vector by zero.")
        return Vector(*(component / scalar for component in self._components))

    def __neg__(self) -> Vector:
        """Return the vector pointing in the opposite direction (``-v``)."""
        return self * -1

    def __abs__(self) -> float:
        """Return the Euclidean length, so ``abs(v)`` mirrors :meth:`magnitude`."""
        return self.magnitude()

    # -- Vector operations --------------------------------------------------

    def magnitude(self) -> float:
        """Return the Euclidean length (magnitude) of the vector.

        Returns
        -------
        float
            The non-negative length ``sqrt(sum(c**2 for c in components))``.
            It is computed with :func:`math.hypot`, so squaring large or small
            components does not overflow or underflow.

        Raises
        ------
        OverflowError
            If an integer component is too large to convert to a float.

        Examples
        --------
        >>> Vector(3, 4).magnitude()
        5.0
        >>> big = 2.0**700  # big * big would overflow to inf
        >>> Vector(3 * big, 4 * big).magnitude() == 5 * big
        True
        """
        return math.hypot(*self._components)

    def dot(self, other: Vector) -> Scalar:
        """Return the dot (scalar) product with ``other``.

        Parameters
        ----------
        other : Vector
            A vector of the same dimension.

        Returns
        -------
        int, float or fractions.Fraction
            The sum of the component-wise products. Integer and fraction
            inputs give an exact result. A result of ``0`` means the vectors
            are orthogonal (perpendicular).

        Raises
        ------
        DimensionMismatchError
            If the vectors differ in dimension.

        Examples
        --------
        >>> Vector(1, 2, 3).dot(Vector(4, 5, 6))
        32
        >>> Vector(1, 0).dot(Vector(0, 1))
        0
        """
        self._check_same_dimension(other)
        # sumprod() is exact for ints and Fractions and uses extended precision
        # for floats; its stub only mentions float, hence the cast.
        return cast(
            Scalar,
            math.sumprod(
                cast(tuple[float, ...], self._components),
                cast(tuple[float, ...], other._components),
            ),
        )

    def cross(self, other: Vector) -> Vector:
        """Return the cross product with ``other``.

        The cross product is orthogonal to both vectors, and its length is
        the area of the parallelogram they span.

        Parameters
        ----------
        other : Vector
            A 3-dimensional vector.

        Returns
        -------
        Vector
            ``self x other``. Integer and fraction inputs give an exact result.

        Raises
        ------
        DimensionError
            If either vector is not 3-dimensional.

        Examples
        --------
        >>> Vector(1, 0, 0).cross(Vector(0, 1, 0))
        Vector(0, 0, 1)
        >>> Vector(1, 0).cross(Vector(0, 1))
        Traceback (most recent call last):
            ...
        vector_calculator.exceptions.DimensionError: The cross product is only \
defined for 3-dimensional vectors, got dimensions 2 and 2.
        """
        if self.dimension != 3 or other.dimension != 3:
            raise DimensionError(
                "The cross product is only defined for 3-dimensional vectors, "
                f"got dimensions {self.dimension} and {other.dimension}."
            )
        a1, a2, a3 = self._components
        b1, b2, b3 = other._components
        return Vector(a2 * b3 - a3 * b2, a3 * b1 - a1 * b3, a1 * b2 - a2 * b1)

    def normalize(self) -> Vector:
        """Return the unit vector that points in the same direction.

        Returns
        -------
        Vector
            A new vector of length ``1`` (up to rounding) with float
            components.

        Raises
        ------
        ZeroVectorError
            If this is a zero vector, which has no direction.
        NonFiniteError
            If a component is ``nan`` or ``inf``.

        Examples
        --------
        >>> Vector(3, 4).normalize()
        Vector(0.6, 0.8)
        >>> Vector(1.5e308, 0).normalize()
        Vector(1.0, 0.0)
        """
        return Vector(
            *self._unit_components(
                "normalize()",
                "The zero vector has no direction and cannot be normalized.",
            )
        )

    def angle(self, other: Vector) -> float:
        """Return the angle to ``other`` in radians.

        Parameters
        ----------
        other : Vector
            A non-zero vector of the same dimension.

        Returns
        -------
        float
            The angle in the closed interval ``[0, pi]``. Use
            :func:`math.degrees` to convert it to degrees.

        Raises
        ------
        DimensionMismatchError
            If the vectors differ in dimension.
        ZeroVectorError
            If either vector is a zero vector.
        NonFiniteError
            If a component is ``nan`` or ``inf``.

        Notes
        -----
        The angle is computed from the unit vectors ``u`` and ``v`` with
        Kahan's formula ``2 * atan2(|u - v|, |u + v|)``, which stays accurate
        for tiny angles and for angles close to ``pi``, where the textbook
        formula ``acos(u . v)`` loses most of its digits.

        Examples
        --------
        >>> Vector(1, 0).angle(Vector(0, 1))
        1.5707963267948966
        >>> Vector(1, 0).angle(Vector(1, 1e-9))
        1e-09
        """
        self._check_same_dimension(other)
        message = "The angle to the zero vector is undefined."
        u = self._unit_components("angle()", message)
        v = other._unit_components("angle()", message)
        difference = math.hypot(*(a - b for a, b in zip(u, v, strict=True)))
        total = math.hypot(*(a + b for a, b in zip(u, v, strict=True)))
        return 2.0 * math.atan2(difference, total)

    def project_onto(self, other: Vector) -> Vector:
        """Return the vector projection of this vector onto ``other``.

        Parameters
        ----------
        other : Vector
            The non-zero vector to project onto, of the same dimension.

        Returns
        -------
        Vector
            The component of this vector that points along ``other``, with
            float components. ``self - self.project_onto(other)`` is
            orthogonal to ``other``.

        Raises
        ------
        DimensionMismatchError
            If the vectors differ in dimension.
        ZeroVectorError
            If ``other`` is a zero vector.
        NonFiniteError
            If a component of either vector is ``nan`` or ``inf``.

        Examples
        --------
        >>> Vector(3, 4).project_onto(Vector(1, 0))
        Vector(3.0, 0.0)
        >>> Vector(2, 0).project_onto(Vector(5, 5))
        Vector(1.0, 1.0)
        """
        self._check_same_dimension(other)
        self._check_finite("project_onto()")
        other._check_finite("project_onto()")
        # proj = (s.o / o.o) * o. Both vectors are first scaled by powers of
        # two (exact), s = 2**k * s' and o = 2**m * o', which gives
        # proj = 2**k * (s'.o' / o'.o') * o'. The scaled dot products can
        # neither overflow nor underflow, and no square root is involved.
        k, s_scaled = _scale_to_unit_range(self._float_components())
        _, o_scaled = _scale_to_unit_range(other._float_components())
        o_squared = math.sumprod(o_scaled, o_scaled)
        if o_squared == 0:
            raise ZeroVectorError("Cannot project onto the zero vector.")
        coefficient = math.sumprod(s_scaled, o_scaled) / o_squared
        return Vector(*(_ldexp(coefficient * o, k) for o in o_scaled))

    def distance_to(self, other: Vector) -> float:
        """Return the Euclidean distance to ``other``.

        Parameters
        ----------
        other : Vector
            A vector of the same dimension.

        Returns
        -------
        float
            The length of ``self - other``, computed with :func:`math.dist`.

        Raises
        ------
        DimensionMismatchError
            If the vectors differ in dimension.

        Examples
        --------
        >>> Vector(1, 2).distance_to(Vector(4, 6))
        5.0
        """
        self._check_same_dimension(other)
        return math.dist(self._float_components(), other._float_components())

    def isclose(
        self, other: Vector, *, rel_tol: float = 1e-09, abs_tol: float = 0.0
    ) -> bool:
        """Return whether this vector is approximately equal to ``other``.

        Two vectors ``a`` and ``b`` are close if their distance is small
        compared to their lengths or below an absolute tolerance::

            |a - b| <= max(rel_tol * max(|a|, |b|), abs_tol)

        For 1-dimensional vectors this is exactly :func:`math.isclose`.

        Parameters
        ----------
        other : Vector
            A vector of the same dimension.
        rel_tol : float, default 1e-09
            The allowed difference relative to the longer vector.
        abs_tol : float, default 0.0
            The allowed absolute difference. Set it when comparing with a zero
            vector: like :func:`math.isclose`, the default treats nothing but
            an exact zero as close to zero.

        Returns
        -------
        bool
            ``True`` if the vectors are close. Vectors with equal infinite
            components are close; a vector containing ``nan`` is never close
            to anything.

        Raises
        ------
        DimensionMismatchError
            If the vectors differ in dimension.
        ValueError
            If a tolerance is negative.

        Notes
        -----
        The comparison measures whole vectors rather than single components.
        It does not depend on the coordinate system, and a component that is
        tiny compared to the vector's length does not decide the result.

        Examples
        --------
        >>> Vector(0.1) + Vector(0.2) == Vector(0.3)
        False
        >>> (Vector(0.1) + Vector(0.2)).isclose(Vector(0.3))
        True
        >>> Vector(1e-12, 0).isclose(Vector(0, 0))
        False
        >>> Vector(1e-12, 0).isclose(Vector(0, 0), abs_tol=1e-9)
        True
        """
        self._check_same_dimension(other)
        if rel_tol < 0 or abs_tol < 0:
            raise ValueError("Tolerances must be non-negative.")
        if self == other:
            return True  # also covers equal infinities
        if not (self._is_finite() and other._is_finite()):
            return False
        # Scale both vectors by the same power of two (exact) so that neither
        # the distance nor the lengths can overflow or underflow.
        exponent, scaled = _scale_to_unit_range(
            self._float_components() + other._float_components()
        )
        a, b = scaled[: self.dimension], scaled[self.dimension :]
        tolerance = max(
            rel_tol * max(math.hypot(*a), math.hypot(*b)),
            _ldexp(abs_tol, -exponent),
        )
        return math.dist(a, b) <= tolerance

    # -- Internal helpers ---------------------------------------------------

    def _check_same_dimension(self, other: Vector) -> None:
        if self.dimension != other.dimension:
            raise DimensionMismatchError(self.dimension, other.dimension)

    def _is_finite(self) -> bool:
        return all(map(math.isfinite, self._components))

    def _check_finite(self, operation: str) -> None:
        if not self._is_finite():
            raise NonFiniteError(
                f"{operation} needs finite components, got {self!r}. The "
                "direction of a vector with nan or inf components is undefined."
            )

    def _float_components(self) -> tuple[float, ...]:
        return tuple(float(component) for component in self._components)

    def _unit_components(self, operation: str, zero_message: str) -> tuple[float, ...]:
        """Return the components of the unit vector in this direction.

        The vector is first scaled by a power of two so that its largest
        component lies in ``[0.5, 1)``. Scaling by a power of two is exact,
        and afterwards the length can neither overflow nor underflow.
        """
        self._check_finite(operation)
        _, scaled = _scale_to_unit_range(self._float_components())
        if not any(scaled):
            raise ZeroVectorError(zero_message)
        length = math.hypot(*scaled)
        return tuple(component / length for component in scaled)


def _invalid_component_message(components: tuple[object, ...], index: int) -> str:
    component = components[index]
    if (
        len(components) == 1
        and isinstance(component, Iterable)
        and not isinstance(component, (str, bytes))
    ):
        return (
            "Vector() takes the components as separate arguments, got a single "
            f"{type(component).__name__}. Use Vector.from_iterable(values) or "
            "Vector(*values) instead."
        )
    return (
        "Vector components must be real numbers, got "
        f"{type(component).__name__} {reprlib.repr(component)} at index {index}."
    )


def _scale_to_unit_range(values: tuple[float, ...]) -> tuple[int, tuple[float, ...]]:
    """Split ``values`` into ``2**exponent * scaled`` with ``max|scaled|`` < 1.

    Returns the exponent and the scaled values. For an all-zero input the
    exponent is ``0`` and the values are returned unchanged.
    """
    largest = max(map(abs, values), default=0.0)
    _, exponent = math.frexp(largest)
    return exponent, tuple(math.ldexp(value, -exponent) for value in values)


def _ldexp(value: float, exponent: int) -> float:
    """Like :func:`math.ldexp`, but overflow yields ``+-inf`` like ``*`` does."""
    try:
        return math.ldexp(value, exponent)
    except OverflowError:
        return math.copysign(math.inf, value)
