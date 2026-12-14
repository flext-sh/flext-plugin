"""Service base for flext-plugin tests.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import override

from flext_tests import FlextTestsServiceBase

import tests
from tests import p


class TestsFlextPluginServiceBase(FlextTestsServiceBase):
    """Plugin test service base with source and test settings namespaces."""

    # NOTE (multi-agent): flext-tests owns fetch_settings; this project
    # declares only its more-specific bootstrap settings type.
    @classmethod
    @override
    def runtime_bootstrap_options(cls) -> p.RuntimeBootstrapOptions:
        return tests.m.RuntimeBootstrapOptions(
            settings_type=tests.TestsFlextPluginSettings
        )


s = TestsFlextPluginServiceBase

__all__: list[str] = ["TestsFlextPluginServiceBase", "s"]
