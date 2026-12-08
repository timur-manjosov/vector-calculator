# Changelog

All notable changes to this project are documented in this file. The format
follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the
project uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.0] - 2026-12-08

### Added

- `vecalc` command-line interface, also available as
  `python -m vector_calculator`, with a command for every operation.
- `Vector.from_iterable()` to create a vector from a list, tuple, generator or
  other iterable.
- `Vector.cross()` for the cross product of 3-dimensional vectors.
- `Vector.distance_to()` for the Euclidean distance.
- `Vector.isclose()` for approximate comparison of floating-point results.
- Support for every `numbers.Real` type as component and scalar, including
  `fractions.Fraction`, which stays exact in arithmetic.
- `Scalar` type alias (`int | float | Fraction`) for type annotations.
- `DimensionError` (base class of `DimensionMismatchError`) and
  `NonFiniteError`.
- `py.typed` marker, so type checkers use the package's annotations.
- `LICENSE` file.

### Changed

- **Breaking:** components must be real numbers. Invalid input that used to
  be accepted silently now raises `TypeError`:
  - `Vector([1, 2, 3])` used to create a 1-dimensional vector holding a list.
    Use `Vector.from_iterable([1, 2, 3])` or `Vector(*values)` instead.
  - Strings, `complex`, `decimal.Decimal` and other non-real values are
    rejected; `Vector("a") + Vector("b")` used to return `Vector('ab')`.
- **Breaking:** `Vector() / 0` raises `ZeroDivisionError`, as division by zero
  already did for vectors with components.
- `normalize()`, `angle()` and `project_onto()` raise `NonFiniteError` for
  vectors with `nan` or `inf` components instead of returning `nan` or
  arbitrary results.
- `==` compares component by component, so a vector containing `nan` is never
  equal to another vector. Before, the result depended on whether both vectors
  held the very same `nan` object.
- `components`, iteration, indexing and `dot()` are annotated with `Scalar`
  instead of `float`, and slicing (`v[1:]`) is annotated to return a tuple.
- Docstrings follow the NumPy style, and all examples are tested.
- The license metadata uses a PEP 639 SPDX expression (`license = "MIT"`).

### Fixed

- Overflow and underflow in intermediate results of `normalize()`, `angle()`
  and `project_onto()`. For example, `Vector(1.5e308, 1.5e308).normalize()`
  returned `Vector(0.0, 0.0)`, `Vector(1e200, 0).project_onto(Vector(1e200, 0))`
  returned `Vector(nan, nan)`, and `Vector(1e-200, 0).angle(Vector(1e-200, 0))`
  raised `ZeroVectorError`.
- Inaccurate angles near 0 and pi: `Vector(1, 0).angle(Vector(1, 1e-9))`
  returned `0.0` instead of `1e-09`, and the angle between `Vector(1e200, 0)`
  and its opposite was `0.0` instead of pi.
- Rounding in projections onto non-axis vectors, such as
  `Vector(2, 0).project_onto(Vector(5, 5))`, which now returns exactly
  `Vector(1.0, 1.0)`.

## [0.1.0] - 2026-06-26

### Added

- Immutable, hashable `Vector` class for any dimension with `+`, `-`, scalar
  `*` and `/`, negation, `abs()`, `magnitude()`, `dot()`, `normalize()`,
  `angle()` and `project_onto()`.
- `VectorError`, `DimensionMismatchError` and `ZeroVectorError`.

[0.2.0]: https://github.com/timur-manjosov/vector-calculator/compare/3e46038...HEAD
[0.1.0]: https://github.com/timur-manjosov/vector-calculator/tree/3e46038
