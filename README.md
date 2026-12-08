# vector-calculator

[![CI](https://github.com/timur-manjosov/vector-calculator/actions/workflows/ci.yml/badge.svg)](https://github.com/timur-manjosov/vector-calculator/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

A small Python library for vectors of any dimension, plus a command-line
calculator. Vectors are immutable, hashable, fully typed, and stay accurate
for very large and very small values. There are no runtime dependencies.

It is meant for scripts, teaching and small geometric computations where
readable code and exact results matter more than raw speed. With integers or
`fractions.Fraction` as components, arithmetic is exact.

```pycon
>>> from vector_calculator import Vector
>>> a, b = Vector(3, 4), Vector(4, 3)
>>> a + b
Vector(7, 7)
>>> a.dot(b), abs(a)
(24, 5.0)
>>> a.normalize()
Vector(0.6, 0.8)

```

## Installation

You need Python 3.12 or newer. Install the latest version from GitHub:

```bash
pip install git+https://github.com/timur-manjosov/vector-calculator
```

This installs the `vector_calculator` package and the `vecalc` command. The
package is not published on PyPI. For a development setup, see
[Development](#development).

## Using the library

Create a vector from its components, or from any iterable with
`Vector.from_iterable`. Every operation returns a new vector.

```pycon
>>> import math
>>> from fractions import Fraction
>>> from vector_calculator import Vector
>>> v = Vector.from_iterable([1, 2, 2])
>>> v.dimension, v.magnitude()
(3, 3.0)
>>> v.cross(Vector(0, 0, 1))
Vector(2, -1, 0)
>>> math.degrees(Vector(1, 0).angle(Vector(0, 2)))
90.0
>>> Vector(Fraction(1, 3), 1) * 3
Vector(Fraction(1, 1), 3)

```

### API overview

| Operation | Meaning | Example | Possible errors |
|---|---|---|---|
| `Vector(*components)` | Create a vector | `Vector(1, 2, 3)` → `Vector(1, 2, 3)` | `TypeError` |
| `Vector.from_iterable(values)` | Create a vector from a list, tuple, generator, ... | `Vector.from_iterable([1, 2])` → `Vector(1, 2)` | `TypeError` |
| `v.components`, `v.dimension`, `len(v)` | Components as a tuple, number of components | `Vector(1, 2).dimension` → `2` | |
| `v[i]`, `v[i:j]`, `iter(v)` | Component, tuple of components, iteration | `Vector(5, 6, 7)[1:]` → `(6, 7)` | `IndexError` |
| `a + b`, `a - b` | Component-wise sum and difference | `Vector(1, 2) + Vector(3, 4)` → `Vector(4, 6)` | `DimensionMismatchError`, `TypeError` |
| `v * k`, `k * v` | Multiply by a real number | `Vector(1, 2) * 3` → `Vector(3, 6)` | `TypeError` |
| `v / k` | Divide by a real number | `Vector(2, 4) / 2` → `Vector(1.0, 2.0)` | `ZeroDivisionError`, `TypeError` |
| `-v` | Opposite vector | `-Vector(1, -2)` → `Vector(-1, 2)` | |
| `a == b`, `hash(v)`, `bool(v)` | Exact equality, hashing, `False` for zero vectors | `Vector(1, 2) == Vector(1.0, 2.0)` → `True` | |
| `v.magnitude()`, `abs(v)` | Euclidean length | `Vector(3, 4).magnitude()` → `5.0` | `OverflowError` |
| `a.dot(b)` | Dot product | `Vector(1, 2, 3).dot(Vector(4, 5, 6))` → `32` | `DimensionMismatchError` |
| `a.cross(b)` | Cross product (3D only) | `Vector(1, 0, 0).cross(Vector(0, 1, 0))` → `Vector(0, 0, 1)` | `DimensionError` |
| `v.normalize()` | Unit vector in the same direction | `Vector(3, 4).normalize()` → `Vector(0.6, 0.8)` | `ZeroVectorError`, `NonFiniteError` |
| `a.angle(b)` | Angle in radians, in `[0, pi]` | `Vector(1, 0).angle(Vector(0, 1))` → `1.5707963267948966` | `DimensionMismatchError`, `ZeroVectorError`, `NonFiniteError` |
| `a.project_onto(b)` | Vector projection of `a` onto `b` | `Vector(3, 4).project_onto(Vector(1, 0))` → `Vector(3.0, 0.0)` | `DimensionMismatchError`, `ZeroVectorError`, `NonFiniteError` |
| `a.distance_to(b)` | Euclidean distance | `Vector(1, 2).distance_to(Vector(4, 6))` → `5.0` | `DimensionMismatchError` |
| `a.isclose(b, *, rel_tol=1e-09, abs_tol=0.0)` | Approximate equality | `Vector(0.1 + 0.2).isclose(Vector(0.3))` → `True` | `DimensionMismatchError`, `ValueError` |

`OverflowError` from `magnitude()` and the other float-based operations only
occurs for integer components that are too large to convert to a float, such
as `10**400`. Every method has a docstring with more details and examples,
for example `help(Vector.isclose)`.

## Command line

`vecalc` (or `python -m vector_calculator`) offers every operation as a
command. Vectors are written as comma-separated components without spaces,
and results are printed in the same format.

```console
$ vecalc add 1,2,3 4,5,6
5,7,9
$ vecalc norm 3,4
5.0
$ vecalc angle 1,0 0,1 --degrees
90.0
$ vecalc mul -1,2 0.5
-0.5,1.0
$ vecalc cross 1,0,0 0,1,0
0,0,1
$ vecalc project 3,4 1,0
3.0,0.0
$ vecalc isclose 0.30000000000000004 0.3
true
```

The commands are `add`, `sub`, `mul`, `div`, `neg`, `dot`, `cross`, `norm`,
`normalize`, `angle`, `project`, `distance`, `isclose`, `equal` and `dim`.
`vecalc --help` lists them with examples, and `vecalc COMMAND --help` explains
a single command.

A component can be an integer, a decimal number (including `1e-9`, `inf` and
`nan`) or a fraction. Negative components work without quoting, and
fractions stay exact:

```console
$ vecalc add -1,2 -3,-4
-4,-2
$ vecalc add 1/2,1 1/3,0
5/6,1
```

Errors are printed to stderr without a traceback. A failed calculation exits
with status 1, invalid input with status 2:

```console
$ vecalc cross 1,2 3,4
vecalc: error: The cross product is only defined for 3-dimensional vectors, got dimensions 2 and 2.
$ vecalc add 1,2 1,x
usage: vecalc add [-h] a b
vecalc add: error: argument b: invalid vector '1,x': 'x' is not a number
```

## Errors, floating point and number types

### Errors

All errors that are specific to vectors derive from `VectorError`, so a
single `except VectorError` catches them. They also derive from
`ValueError`, as in the first release.

```text
VectorError
├── DimensionError            cross product of non-3D vectors
│   └── DimensionMismatchError  two vectors of different dimensions
├── ZeroVectorError           direction of the zero vector
└── NonFiniteError            direction of a vector with nan or inf
```

Invalid types raise the built-in `TypeError`. Division by zero raises
`ZeroDivisionError` in every dimension, including for `Vector()`.

```pycon
>>> Vector([1, 2])
Traceback (most recent call last):
    ...
TypeError: Vector() takes the components as separate arguments, got a single list. Use Vector.from_iterable(values) or Vector(*values) instead.

```

### Comparing floating-point results

`==` compares exactly, like `float`. Results of floating-point arithmetic
often differ in the last digit, so compare them with `isclose`:

```pycon
>>> Vector(0.1) + Vector(0.2) == Vector(0.3)
False
>>> (Vector(0.1) + Vector(0.2)).isclose(Vector(0.3))
True

```

`isclose` measures whole vectors: `a` and `b` are close if
`|a - b| <= max(rel_tol * max(|a|, |b|), abs_tol)`. The defaults are those of
`math.isclose`, and for 1-dimensional vectors the result is the same. As with
`math.isclose`, nothing but an exact zero is close to a zero vector unless you
pass `abs_tol`:

```pycon
>>> Vector(1e-12, 0).isclose(Vector(0, 0))
False
>>> Vector(1e-12, 0).isclose(Vector(0, 0), abs_tol=1e-9)
True

```

### Number types

Components and scalars can be any real number: `int`, `float`,
`fractions.Fraction`, `bool` (as in Python, a kind of `int`) and other types
registered as `numbers.Real`. Strings, `complex` and `decimal.Decimal` are
rejected. For type checkers, the alias `vector_calculator.Scalar` is
`int | float | Fraction`.

Arithmetic (`+`, `-`, `*`, `/`, `dot`, `cross`) keeps the component types, so
integers and fractions stay exact. Lengths, directions, angles, projections
and distances are computed with floats.

```pycon
>>> Vector(Fraction(1, 2), Fraction(1, 3)).dot(Vector(1, 1))
Fraction(5, 6)
>>> Vector(Fraction(3), Fraction(4)).normalize()
Vector(0.6, 0.8)

```

### nan and inf

`nan` and `inf` are valid components and follow IEEE 754, as they do for
`float`. Arithmetic overflow produces `inf` rather than an error, and a vector
that contains `nan` is not equal to anything, not even to itself. Operations
that need a direction (`normalize`, `angle`, `project_onto`) raise
`NonFiniteError` instead of returning `nan`.

```pycon
>>> Vector(1e308, 0) * 10
Vector(inf, 0)
>>> Vector(math.nan) == Vector(math.nan)
False

```

## Design decisions and limits

- **Immutable values.** A vector never changes after creation, so it can be
  shared freely and used as a dictionary key.
- **Accurate at the extremes.** Lengths and directions are computed on copies
  scaled by a power of two, which is exact, so squaring a component can
  neither overflow nor underflow. Angles use Kahan's formula
  `2 * atan2(|u - v|, |u + v|)` instead of `acos`, which loses precision near
  0 and pi:

  ```pycon
  >>> Vector(1, 0).angle(Vector(1, 1e-9))
  1e-09
  >>> Vector(1.5e308, 1.5e308).normalize().isclose(Vector(1, 1).normalize())
  True

  ```

- **Strict input.** Invalid components fail early with a clear message
  instead of producing odd results later.
- **Small and dependency-free.** One class, a handful of exceptions and a
  command-line wrapper, in pure Python.

Use [NumPy](https://numpy.org) instead when you work with many vectors at
once, need matrices, broadcasting or linear algebra beyond single vectors, or
care about speed: each operation here is a Python-level loop, which is many
times slower than NumPy's compiled array operations. Also out of scope are
complex vectors, in-place updates and cross products in other than three
dimensions.

## Development

```bash
git clone https://github.com/timur-manjosov/vector-calculator
cd vector-calculator
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

The checks that run in CI on Python 3.12 to 3.15:

```bash
ruff check .                       # lint
ruff format --check .              # formatting
mypy --strict src tests examples   # types
pytest                             # tests, docstring examples and README
python -m build                    # sdist and wheel
```

`pytest` also runs the examples in docstrings and in this README, including
the `vecalc` sessions above. `HYPOTHESIS_PROFILE=thorough pytest` runs the
property-based tests with many more examples. Changes are listed in
[CHANGELOG.md](CHANGELOG.md), and [`examples/demo.py`](examples/demo.py) is a
runnable tour of the API.

```text
src/vector_calculator/
├── __init__.py     public API and version
├── vector.py       the Vector class
├── exceptions.py   the error hierarchy
├── cli.py          the vecalc command
└── __main__.py     python -m vector_calculator
```

## License

MIT, see [LICENSE](LICENSE).
