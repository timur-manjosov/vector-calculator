"""Command-line interface for :mod:`vector_calculator`.

The ``vecalc`` command (also available as ``python -m vector_calculator``)
exposes every public vector operation. Vectors are written as comma-separated
components without spaces, for example ``1,2,3`` or ``-0.5,1/3``, and results
are printed in the same format.

This module only parses input and formats output; all mathematics happens in
:class:`vector_calculator.Vector`.
"""

from __future__ import annotations

import argparse
import math
import re
import sys
from collections.abc import Callable, Sequence
from fractions import Fraction

from vector_calculator import Scalar, Vector, VectorError, __version__

__all__ = ["format_number", "format_vector", "main", "parse_number", "parse_vector"]

PROG = "vecalc"

EXAMPLES = """\
examples:
  vecalc add 1,2,3 4,5,6          ->  5,7,9
  vecalc mul -1,2 3               ->  -3,6
  vecalc norm 3,4                 ->  5.0
  vecalc angle 1,0 0,1 --degrees  ->  90.0
  vecalc cross 1,0,0 0,1,0        ->  0,0,1
  vecalc add 1/2,1 1/3,0          ->  5/6,1

Vectors are comma-separated components without spaces. A component is an
integer (3), a decimal number (-0.5, 1e-9, inf, nan) or a fraction (1/3).
Run 'vecalc COMMAND --help' for help on a single command.
"""

# A token that starts with "-" followed by a digit, a dot, "inf" or "nan" is a
# negative number or vector, never an option: all options start with "--" or
# are "-h". Depending on the Python version, argparse would treat a token such
# as "-1,2" as an unknown option.
_NEGATIVE_VALUE = re.compile(r"-(\d|\.\d|inf|nan)", re.IGNORECASE)


# -- Parsing and formatting --------------------------------------------------


def parse_number(text: str) -> Scalar:
    """Parse an integer, a decimal number or a fraction such as ``1/3``.

    Parameters
    ----------
    text : str
        The number as written on the command line.

    Returns
    -------
    int, float or fractions.Fraction
        The most exact type that represents ``text``.

    Raises
    ------
    ValueError
        If ``text`` is not a number.

    Examples
    --------
    >>> parse_number("3"), parse_number("-0.5"), parse_number("1/3")
    (3, -0.5, Fraction(1, 3))
    """
    text = text.strip()
    try:
        return int(text)
    except ValueError:
        pass
    try:
        return float(text)
    except ValueError:
        pass
    if "/" in text:
        try:
            return Fraction(text)
        except (ValueError, ZeroDivisionError):
            pass
    raise ValueError(f"{text!r} is not a number")


def parse_vector(text: str) -> Vector:
    """Parse comma-separated components such as ``1,-2,3/4`` into a vector.

    Parameters
    ----------
    text : str
        The vector as written on the command line.

    Returns
    -------
    Vector
        The parsed vector.

    Raises
    ------
    ValueError
        If ``text`` is empty or a component is not a number.

    Examples
    --------
    >>> parse_vector("1,-2,3/4")
    Vector(1, -2, Fraction(3, 4))
    """
    text = text.strip()
    if not text:
        raise ValueError("a vector needs at least one component")
    return Vector.from_iterable(parse_number(part) for part in text.split(","))


def format_number(value: Scalar) -> str:
    """Format a number so that :func:`parse_number` reads it back unchanged.

    Examples
    --------
    >>> format_number(5), format_number(0.1), format_number(Fraction(5, 6))
    ('5', '0.1', '5/6')
    """
    if isinstance(value, Fraction):
        return str(value)
    return repr(value)


def format_vector(vector: Vector) -> str:
    """Format a vector in the input format of :func:`parse_vector`.

    Examples
    --------
    >>> format_vector(Vector(0.6, 0.8))
    '0.6,0.8'
    """
    return ",".join(format_number(component) for component in vector)


def _vector_argument(text: str) -> Vector:
    try:
        return parse_vector(text)
    except (ValueError, TypeError) as error:
        raise argparse.ArgumentTypeError(
            f"invalid vector {text.strip()!r}: {error}"
        ) from None


def _number_argument(text: str) -> Scalar:
    try:
        return parse_number(text)
    except ValueError as error:
        raise argparse.ArgumentTypeError(f"invalid number: {error}") from None


def _protect_negative_values(argv: Sequence[str]) -> list[str]:
    # A leading space keeps argparse from reading "-1,2" as an option on every
    # supported Python version; the parsers above strip it again.
    return [" " + arg if _NEGATIVE_VALUE.match(arg) else arg for arg in argv]


# -- Commands ----------------------------------------------------------------

type Handler = Callable[[argparse.Namespace], str]


def _format_bool(value: bool) -> str:
    return "true" if value else "false"


def _angle(args: argparse.Namespace) -> str:
    radians = args.a.angle(args.b)
    # Converting the unit for display is presentation, not vector maths.
    return format_number(math.degrees(radians) if args.degrees else radians)


def _isclose(args: argparse.Namespace) -> str:
    close = args.a.isclose(args.b, rel_tol=args.rel_tol, abs_tol=args.abs_tol)
    return _format_bool(close)


# name -> (operands, handler, one-line help, example)
_COMMANDS: dict[str, tuple[str, Handler, str, str]] = {
    "add": (
        "ab",
        lambda args: format_vector(args.a + args.b),
        "add two vectors: a + b",
        "vecalc add 1,2,3 4,5,6",
    ),
    "sub": (
        "ab",
        lambda args: format_vector(args.a - args.b),
        "subtract two vectors: a - b",
        "vecalc sub 4,5,6 1,2,3",
    ),
    "mul": (
        "ak",
        lambda args: format_vector(args.a * args.k),
        "multiply a vector by a number: a * k",
        "vecalc mul 1,2 3",
    ),
    "div": (
        "ak",
        lambda args: format_vector(args.a / args.k),
        "divide a vector by a number: a / k",
        "vecalc div 3,6 3",
    ),
    "neg": (
        "a",
        lambda args: format_vector(-args.a),
        "negate a vector: -a",
        "vecalc neg 1,-2",
    ),
    "dot": (
        "ab",
        lambda args: format_number(args.a.dot(args.b)),
        "dot product a . b",
        "vecalc dot 1,2,3 4,5,6",
    ),
    "cross": (
        "ab",
        lambda args: format_vector(args.a.cross(args.b)),
        "cross product a x b of two 3-dimensional vectors",
        "vecalc cross 1,0,0 0,1,0",
    ),
    "norm": (
        "a",
        lambda args: format_number(args.a.magnitude()),
        "Euclidean length (magnitude) |a|",
        "vecalc norm 3,4",
    ),
    "normalize": (
        "a",
        lambda args: format_vector(args.a.normalize()),
        "unit vector in the direction of a",
        "vecalc normalize 3,4",
    ),
    "angle": (
        "ab",
        _angle,
        "angle between a and b, in radians unless --degrees is given",
        "vecalc angle 1,0 0,1 --degrees",
    ),
    "project": (
        "ab",
        lambda args: format_vector(args.a.project_onto(args.b)),
        "vector projection of a onto b",
        "vecalc project 3,4 1,0",
    ),
    "distance": (
        "ab",
        lambda args: format_number(args.a.distance_to(args.b)),
        "Euclidean distance between a and b",
        "vecalc distance 1,2 4,6",
    ),
    "isclose": (
        "ab",
        _isclose,
        "whether a and b are approximately equal (prints true or false)",
        "vecalc isclose 0.30000000000000004 0.3",
    ),
    "equal": (
        "ab",
        lambda args: _format_bool(args.a == args.b),
        "whether a and b are exactly equal (prints true or false)",
        "vecalc equal 1,2 1.0,2.0",
    ),
    "dim": (
        "a",
        lambda args: str(args.a.dimension),
        "number of components of a",
        "vecalc dim 1,2,3",
    ),
}

_OPERANDS = {
    "a": ("a", _vector_argument, "a vector, e.g. 1,2,3"),
    "b": ("b", _vector_argument, "a second vector of the same dimension"),
    "k": ("k", _number_argument, "a number, e.g. 2, -0.5 or 1/3"),
}


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser for ``vecalc``.

    Returns
    -------
    argparse.ArgumentParser
        The parser with one subcommand per vector operation.
    """
    parser = argparse.ArgumentParser(
        prog=PROG,
        description="Calculate with n-dimensional vectors.",
        epilog=EXAMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    commands = parser.add_subparsers(
        title="commands", metavar="COMMAND", dest="command", required=True
    )
    for name, (operands, handler, summary, example) in _COMMANDS.items():
        command = commands.add_parser(
            name,
            help=summary,
            description=summary[0].upper() + summary[1:] + ".",
            epilog=f"example:\n  {example}",
            formatter_class=argparse.RawDescriptionHelpFormatter,
        )
        for operand in operands:
            dest, parse, operand_help = _OPERANDS[operand]
            command.add_argument(dest, type=parse, help=operand_help)
        command.set_defaults(handler=handler)
    commands.choices["angle"].add_argument(
        "--degrees", action="store_true", help="print the angle in degrees"
    )
    isclose = commands.choices["isclose"]
    isclose.add_argument(
        "--rel-tol",
        type=float,
        default=1e-09,
        help="relative tolerance (default: %(default)s)",
    )
    isclose.add_argument(
        "--abs-tol",
        type=float,
        default=0.0,
        help="absolute tolerance (default: %(default)s)",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run ``vecalc`` and return its exit status.

    Parameters
    ----------
    argv : sequence of str, optional
        The arguments without the program name. Defaults to ``sys.argv[1:]``.

    Returns
    -------
    int
        ``0`` on success and ``1`` if the operation failed. Invalid usage
        exits with status ``2`` through :mod:`argparse`.
    """
    parser = build_parser()
    arguments = sys.argv[1:] if argv is None else argv
    args = parser.parse_args(_protect_negative_values(arguments))
    handler: Handler = args.handler
    try:
        output = handler(args)
    except (VectorError, ArithmeticError, ValueError) as error:
        print(f"{PROG}: error: {error}", file=sys.stderr)
        return 1
    print(output)
    return 0
