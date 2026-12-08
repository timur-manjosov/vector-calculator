"""Check that every example shown in the README produces the shown output.

The ``pycon`` blocks run as doctests (see ``testpaths`` in pyproject.toml).
This module covers the rest: the ``vecalc`` sessions in ``console`` blocks and
the example column of the API table.
"""

from __future__ import annotations

import contextlib
import math
import re
import shlex
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import pytest

from vector_calculator import Vector, cli

README = (Path(__file__).resolve().parent.parent / "README.md").read_text("utf-8")


def console_sessions() -> list[tuple[str, str]]:
    """Return (command line, expected output) for every ``$ vecalc`` line."""
    sessions = []
    for block in re.findall(r"```console\n(.*?)```", README, re.DOTALL):
        for chunk in re.split(r"^\$ ", block, flags=re.MULTILINE)[1:]:
            command, _, output = chunk.partition("\n")
            sessions.append((command, output))
    return sessions


def table_examples() -> list[tuple[str, str]]:
    """Return (expression, expected repr) from the API table."""
    return re.findall(
        r"^\|[^|]*\|[^|]*\| `([^`]+)` → `([^`]+)` \|", README, re.MULTILINE
    )


def test_readme_has_examples() -> None:
    assert len(console_sessions()) >= 10
    assert len(table_examples()) >= 15


@pytest.mark.parametrize(("command", "expected"), console_sessions())
def test_console_session(
    capsys: pytest.CaptureFixture[str], command: str, expected: str
) -> None:
    program, *argv = shlex.split(command)
    assert program == "vecalc"
    with contextlib.suppress(SystemExit):  # argparse exits on usage errors
        cli.main(argv)
    captured = capsys.readouterr()
    assert captured.out + captured.err == expected


@pytest.mark.parametrize(("expression", "expected"), table_examples())
def test_api_table_example(expression: str, expected: str) -> None:
    namespace = {"Vector": Vector, "Fraction": Fraction, "math": math}
    assert repr(eval(expression, namespace)) == expected


def test_demo_script_runs() -> None:
    demo = Path(__file__).resolve().parent.parent / "examples" / "demo.py"
    result = subprocess.run(
        [sys.executable, str(demo)], capture_output=True, text=True, check=False
    )
    assert result.returncode == 0, result.stderr
    assert "isclose(0.3)      : True" in result.stdout
    assert result.stderr == ""
