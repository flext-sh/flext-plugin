"""Test utilities for flext-plugin.

Provides TestsFlextPluginUtilities, combining TestsFlextUtilities with
FlextPluginUtilities for test-specific utility definitions.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_tests import FlextTestsUtilities

from tests import FlextPluginUtilities


class TestsFlextPluginUtilities(FlextTestsUtilities, FlextPluginUtilities):
    """Test utilities combining TestsFlextUtilities with flext-plugin utilities."""

    class Tests(FlextTestsUtilities.Tests):
        """Internal tests declarations.

        The real protocol-conforming collaborators (``u.Plugin.FilePluginLoader``,
        ``u.Plugin.EchoExecutor``, ``u.Plugin.FailingExecutor``) are injected
        through the API constructor directly; tests keep no copies of them.
        """


u = TestsFlextPluginUtilities
__all__: list[str] = ["TestsFlextPluginUtilities", "u"]
