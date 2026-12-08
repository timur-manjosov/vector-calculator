"""Run the examples embedded in the documentation."""

from __future__ import annotations

import doctest

from vector_calculator import vector as vector_module


def test_docstring_examples() -> None:
    results = doctest.testmod(vector_module, verbose=False)
    assert results.failed == 0
