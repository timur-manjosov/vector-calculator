"""Shared test configuration.

Set ``HYPOTHESIS_PROFILE=thorough`` to run the property-based tests with many
more examples than the default.
"""

from __future__ import annotations

import os

from hypothesis import settings

settings.register_profile("thorough", max_examples=3000)
settings.load_profile(os.environ.get("HYPOTHESIS_PROFILE", "default"))
