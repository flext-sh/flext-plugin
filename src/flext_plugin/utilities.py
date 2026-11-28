# AUTO-GENERATED FILE — Regenerate with: make check
"""FLEXT Plugin Utilities - Domain-specific utilities for plugin management.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_cli import FlextCliUtilities

from flext_plugin._utilities import (
    FlextPluginImplementations,
    FlextPluginPlatform,
    FlextPluginUtilitiesMetadata,
)


class FlextPluginUtilities(FlextCliUtilities):
    """composition-based utilities using Python 3.13+ patterns."""

    class Plugin(
        FlextPluginImplementations,
        FlextPluginUtilitiesMetadata,
        FlextPluginPlatform,
    ):
        """Plugin discovery and validation utilities."""


u = FlextPluginUtilities

__all__: list[str] = [
    "FlextPluginPlatform",
    "FlextPluginUtilities",
    "u",
]
