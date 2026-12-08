"""A small, immutable n-dimensional vector library.

The package exports the :class:`Vector` class, the :data:`Scalar` type alias
for its components and the exception hierarchy rooted at :class:`VectorError`.
It has no runtime dependencies.

Examples
--------
>>> from vector_calculator import Vector
>>> v = Vector(3, 4)
>>> v.normalize()
Vector(0.6, 0.8)
>>> v.angle(Vector(4, 3)) < 0.3
True
"""

from __future__ import annotations

from vector_calculator.exceptions import (
    DimensionError,
    DimensionMismatchError,
    NonFiniteError,
    VectorError,
    ZeroVectorError,
)
from vector_calculator.vector import Scalar, Vector

__all__ = [
    "DimensionError",
    "DimensionMismatchError",
    "NonFiniteError",
    "Scalar",
    "Vector",
    "VectorError",
    "ZeroVectorError",
]
__version__ = "0.2.0"
