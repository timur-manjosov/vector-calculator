"""Exception hierarchy for the :mod:`vector_calculator` package.

All package-specific errors derive from :class:`VectorError`, so callers can
catch every error this library raises for invalid vector operations with a
single ``except VectorError``. The concrete errors also inherit from
:class:`ValueError`, which keeps them compatible with code written for the
first release, where plain ``ValueError`` was raised.

Invalid argument *types* raise the built-in :class:`TypeError`, and division
by zero raises the built-in :class:`ZeroDivisionError`, as in Python itself.

Examples
--------
>>> from vector_calculator import Vector, VectorError
>>> try:
...     Vector(1, 2) + Vector(1, 2, 3)
... except VectorError as error:
...     print(error)
Vectors must have the same dimension, got 2 and 3.
"""

from __future__ import annotations

__all__ = [
    "DimensionError",
    "DimensionMismatchError",
    "NonFiniteError",
    "VectorError",
    "ZeroVectorError",
]


class VectorError(Exception):
    """Base class for every error raised by :mod:`vector_calculator`."""


class DimensionError(VectorError, ValueError):
    """Raised when an operation does not support a vector's dimension.

    Examples
    --------
    The cross product is only defined in three dimensions:

    >>> from vector_calculator import Vector
    >>> Vector(1, 0).cross(Vector(0, 1))
    Traceback (most recent call last):
        ...
    vector_calculator.exceptions.DimensionError: The cross product is only \
defined for 3-dimensional vectors, got dimensions 2 and 2.
    """


class DimensionMismatchError(DimensionError):
    """Raised when an operation needs two vectors of equal dimension.

    Parameters
    ----------
    left : int
        The dimension of the left operand.
    right : int
        The dimension of the right operand.

    Attributes
    ----------
    left : int
        The dimension of the left operand.
    right : int
        The dimension of the right operand.
    """

    def __init__(self, left: int, right: int) -> None:
        self.left = left
        self.right = right
        super().__init__(
            f"Vectors must have the same dimension, got {left} and {right}."
        )


class ZeroVectorError(VectorError, ValueError):
    """Raised when an operation is undefined for the zero vector.

    Examples are normalization, the angle to another vector, and projection
    onto the zero vector -- none of which have a defined direction.

    Examples
    --------
    >>> from vector_calculator import Vector
    >>> Vector(0, 0).normalize()
    Traceback (most recent call last):
        ...
    vector_calculator.exceptions.ZeroVectorError: The zero vector has no \
direction and cannot be normalized.
    """


class NonFiniteError(VectorError, ValueError):
    """Raised when an operation needs finite components but got nan or inf.

    Arithmetic follows IEEE 754 and propagates ``nan`` and ``inf``, but
    operations that need a direction -- normalization, angles and
    projections -- are undefined for such vectors.

    Examples
    --------
    >>> import math
    >>> from vector_calculator import Vector
    >>> Vector(math.inf, 0).normalize()
    Traceback (most recent call last):
        ...
    vector_calculator.exceptions.NonFiniteError: normalize() needs finite \
components, got Vector(inf, 0). The direction of a vector with nan or inf \
components is undefined.
    """
