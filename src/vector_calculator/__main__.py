"""Allow running the command-line interface as ``python -m vector_calculator``."""

from vector_calculator.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
