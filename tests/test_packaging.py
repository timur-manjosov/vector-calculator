"""Checks for the files that ship with the package."""

from __future__ import annotations

import importlib.metadata
import tomllib
from importlib.resources import files
from pathlib import Path

import vector_calculator

ROOT = Path(__file__).resolve().parent.parent


def test_package_is_marked_as_typed() -> None:
    # PEP 561: without this marker, type checkers ignore the annotations.
    assert files(vector_calculator).joinpath("py.typed").is_file()


def test_license_file_exists_and_matches_metadata() -> None:
    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    assert license_text.startswith("MIT License")
    assert "Copyright (c) 2026 Timur Manjosov" in license_text

    project = tomllib.loads((ROOT / "pyproject.toml").read_text("utf-8"))["project"]
    # PEP 639: an SPDX expression plus the license files, no legacy table.
    assert project["license"] == "MIT"
    assert project["license-files"] == ["LICENSE"]
    assert not any(c.startswith("License ::") for c in project["classifiers"])


def test_installed_metadata_matches_package_version() -> None:
    assert (
        importlib.metadata.version("vector-calculator") == vector_calculator.__version__
    )
