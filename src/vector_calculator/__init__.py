"""vector_calculator: a small, immutable n-dimensional vector library."""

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
    "Scalar",
    "Vector",
    "VectorError",
    "DimensionError",
    "DimensionMismatchError",
    "ZeroVectorError",
    "NonFiniteError",
]
__version__ = "0.1.0"
