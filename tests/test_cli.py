"""Tests for the ``vecalc`` command-line interface."""

from __future__ import annotations

import inspect
import os
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import pytest

from vector_calculator import Vector, cli

SRC = Path(__file__).resolve().parent.parent / "src"


def run(capsys: pytest.CaptureFixture[str], *argv: str) -> tuple[int, str, str]:
    """Run the CLI in-process and return (exit status, stdout, stderr)."""
    try:
        status = cli.main(list(argv))
    except SystemExit as exit_:  # argparse usage errors, --help, --version
        status = exit_.code if isinstance(exit_.code, int) else 1
    captured = capsys.readouterr()
    return status, captured.out, captured.err


@pytest.mark.parametrize(
    ("argv", "expected"),
    [
        (["add", "1,2,3", "4,5,6"], "5,7,9"),
        (["sub", "4,5,6", "1,2,3"], "3,3,3"),
        (["mul", "1,2", "3"], "3,6"),
        (["mul", "1,2", "0.5"], "0.5,1.0"),
        (["div", "3,6", "3"], "1.0,2.0"),
        (["neg", "1,-2"], "-1,2"),
        (["dot", "1,2,3", "4,5,6"], "32"),
        (["cross", "1,0,0", "0,1,0"], "0,0,1"),
        (["norm", "3,4"], "5.0"),
        (["normalize", "3,4"], "0.6,0.8"),
        (["angle", "1,0", "0,1"], "1.5707963267948966"),
        (["angle", "1,0", "0,1", "--degrees"], "90.0"),
        (["project", "3,4", "1,0"], "3.0,0.0"),
        (["distance", "1,2", "4,6"], "5.0"),
        (["isclose", "0.30000000000000004", "0.3"], "true"),
        (["isclose", "1", "1.1"], "false"),
        (["isclose", "1", "1.1", "--rel-tol", "0.2"], "true"),
        (["isclose", "0", "1e-12", "--abs-tol", "1e-9"], "true"),
        (["equal", "1,2", "1.0,2.0"], "true"),
        (["equal", "1,2", "2,1"], "false"),
        (["dim", "1,2,3"], "3"),
    ],
)
def test_every_operation(
    capsys: pytest.CaptureFixture[str], argv: list[str], expected: str
) -> None:
    assert run(capsys, *argv) == (0, expected + "\n", "")


@pytest.mark.parametrize(
    ("argv", "expected"),
    [
        (["add", "-1,2", "3,4"], "2,6"),
        (["add", "1,2", "-3,-4"], "-2,-2"),
        (["add", "-1,-2", "-3,-4"], "-4,-6"),
        (["mul", "-1,2", "-3"], "3,-6"),
        (["neg", "-1"], "1"),
        (["neg", "-.5,1"], "0.5,-1"),
        (["neg", "-1/2,1"], "1/2,-1"),
        (["neg", "-inf,1"], "inf,-1"),
        (["neg", "-1e-3"], "0.001"),
        (["angle", "-1,0", "0,1", "--degrees"], "90.0"),
        (["angle", "--degrees", "-1,0", "0,-1"], "90.0"),
    ],
)
def test_negative_components_are_not_mistaken_for_options(
    capsys: pytest.CaptureFixture[str], argv: list[str], expected: str
) -> None:
    assert run(capsys, *argv) == (0, expected + "\n", "")


@pytest.mark.parametrize(
    ("argv", "expected"),
    [
        (["add", "1/2,1", "1/3,0"], "5/6,1"),
        (["mul", "1,2", "1/2"], "1/2,1"),
        (["dot", "1/2,1/3", "1,1"], "5/6"),
        (["add", "0.1", "0.2"], "0.30000000000000004"),
        (["add", "inf,nan", "1,1"], "inf,nan"),
        (["norm", "1e200,1e200"], "1.414213562373095e+200"),
    ],
)
def test_output_uses_the_input_format(
    capsys: pytest.CaptureFixture[str], argv: list[str], expected: str
) -> None:
    assert run(capsys, *argv) == (0, expected + "\n", "")


@pytest.mark.parametrize(
    ("argv", "message"),
    [
        (["cross", "1,2", "3,4"], "only defined for 3-dimensional vectors"),
        (["add", "1,2", "1,2,3"], "same dimension"),
        (["div", "1,2", "0"], "divide a vector by zero"),
        (["normalize", "0,0"], "zero vector"),
        (["angle", "1,0", "0,0"], "zero vector"),
        (["normalize", "inf,1"], "finite"),
        (["isclose", "1", "1", "--rel-tol", "-1"], "non-negative"),
    ],
)
def test_math_errors_exit_with_status_1(
    capsys: pytest.CaptureFixture[str], argv: list[str], message: str
) -> None:
    status, out, err = run(capsys, *argv)
    assert status == 1
    assert out == ""
    assert err.startswith("vecalc: error: ")
    assert message in err
    assert "Traceback" not in err


@pytest.mark.parametrize(
    ("argv", "message"),
    [
        (["add", "1,2", "1,x"], "invalid vector '1,x': 'x' is not a number"),
        (["add", "1,,2", "1,2,3"], "is not a number"),
        (["add", "1,2", ""], "at least one component"),
        (["mul", "1,2", "two"], "invalid number"),
        (["neg", "1/0"], "is not a number"),
        (["neg", "__import__('os')"], "is not a number"),
        (["add", "1,2"], "required"),
        (["frobnicate", "1,2"], "invalid choice"),
        ([], "required"),
    ],
)
def test_usage_errors_exit_with_status_2(
    capsys: pytest.CaptureFixture[str], argv: list[str], message: str
) -> None:
    status, out, err = run(capsys, *argv)
    assert status == 2
    assert out == ""
    assert message in err
    assert "Traceback" not in err


def test_help_lists_every_command_and_shows_examples(
    capsys: pytest.CaptureFixture[str],
) -> None:
    status, out, _ = run(capsys, "--help")
    assert status == 0
    for command in cli._COMMANDS:
        assert command in out
    assert "examples:" in out
    assert "vecalc angle 1,0 0,1 --degrees" in out


@pytest.mark.parametrize("command", ["add", "angle", "isclose", "mul"])
def test_command_help_shows_an_example(
    capsys: pytest.CaptureFixture[str], command: str
) -> None:
    status, out, _ = run(capsys, command, "--help")
    assert status == 0
    assert f"example:\n  vecalc {command} " in out


def test_version(capsys: pytest.CaptureFixture[str]) -> None:
    from vector_calculator import __version__

    status, out, _ = run(capsys, "--version")
    assert (status, out) == (0, f"vecalc {__version__}\n")


def test_parse_and_format_round_trip() -> None:
    for text in ["1,2,3", "-0.5,1e-09", "1/3,-2/7", "inf,-inf"]:
        assert cli.format_vector(cli.parse_vector(text)) == text
    assert cli.parse_vector(" -1,2") == Vector(-1, 2)
    assert cli.parse_number("2/4") == Fraction(1, 2)


def test_cli_contains_no_eval_or_exec() -> None:
    source = inspect.getsource(cli)
    assert "eval(" not in source
    assert "exec(" not in source


def test_python_dash_m_entry_point() -> None:
    env = {**os.environ, "PYTHONPATH": str(SRC)}
    result = subprocess.run(
        [sys.executable, "-m", "vector_calculator", "add", "-1,2", "3,4"],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )
    assert (result.returncode, result.stdout, result.stderr) == (0, "2,6\n", "")


def test_python_dash_m_reports_errors_without_traceback() -> None:
    env = {**os.environ, "PYTHONPATH": str(SRC)}
    result = subprocess.run(
        [sys.executable, "-m", "vector_calculator", "normalize", "0,0"],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )
    assert result.returncode == 1
    assert result.stdout == ""
    assert result.stderr.startswith("vecalc: error: ")
    assert "Traceback" not in result.stderr
