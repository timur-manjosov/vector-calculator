"""Runnable tour of the public :class:`vector_calculator.Vector` API.

Run it with::

    python examples/demo.py
"""

from __future__ import annotations

import math
from collections.abc import Callable
from fractions import Fraction

from vector_calculator import Vector, VectorError


def main() -> None:
    v1 = Vector(3, 4)
    v2 = Vector(1, 2)
    print(f"v1 = {v1}")
    print(f"v2 = {v2}")

    print("\nArithmetic")
    print(f"  v1 + v2           = {v1 + v2}")
    print(f"  v1 - v2           = {v1 - v2}")
    print(f"  2 * v1            = {2 * v1}")
    print(f"  v1 / 2            = {v1 / 2}")
    print(f"  -v1               = {-v1}")

    print("\nLengths, products and directions")
    print(f"  |v1|              = {abs(v1)}")
    print(f"  v1 . v2           = {v1.dot(v2)}")
    print(f"  v1 normalized     = {v1.normalize()}")
    print(f"  distance v1 -> v2 = {v1.distance_to(v2)}")
    angle = Vector(1, 0).angle(Vector(0, 1))
    print(f"  angle(x, y)       = {angle} rad = {math.degrees(angle)} deg")
    print(f"  v1 onto x-axis    = {v1.project_onto(Vector(1, 0))}")
    print(f"  x cross y         = {Vector(1, 0, 0).cross(Vector(0, 1, 0))}")

    print("\nCreating vectors from iterables")
    squares = Vector.from_iterable(n * n for n in range(1, 4))
    print(f"  from_iterable     = {squares}")

    print("\nFloating point and exact arithmetic")
    total = Vector(0.1) + Vector(0.2)
    print(f"  0.1 + 0.2         = {total}")
    print(f"  == Vector(0.3)    : {total == Vector(0.3)}")
    print(f"  isclose(0.3)      : {total.isclose(Vector(0.3))}")
    third = Vector(Fraction(1, 3), Fraction(2, 3))
    print(f"  3 * {third} = {3 * third}")

    print("\nErrors")
    failing: list[tuple[str, Callable[[], object]]] = [
        ("normalize the zero vector", lambda: Vector(0, 0).normalize()),
        ("add 2D and 3D vectors", lambda: Vector(1, 2) + Vector(1, 2, 3)),
        ("cross product in 2D", lambda: Vector(1, 0).cross(Vector(0, 1))),
    ]
    for description, operation in failing:
        try:
            operation()
        except VectorError as error:
            print(f"  {description}: {type(error).__name__}: {error}")


if __name__ == "__main__":
    main()
