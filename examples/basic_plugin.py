"""Basic Plugin Example - Minimal functional plugin demonstration.

This example shows how to create and use a basic plugin with the FLEXT Plugin system.
Demonstrates core functionality without external dependencies.

Usage:
    python examples/basic_plugin.py

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import flext_plugin


def main() -> None:
    """Demonstrate basic plugin creation and usage."""
    api = flext_plugin.FlextPluginApi.fetch_global()
    _ = api.list_plugins()


if __name__ == "__main__":
    main()
