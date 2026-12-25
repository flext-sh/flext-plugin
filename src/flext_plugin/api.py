"""Public MRO facade of the plugin platform service.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_plugin import FlextPluginPlatform


class FlextPluginApi(FlextPluginPlatform.PluginPlatformService):
    """Expose the plugin operations; the owning service composes its ports."""


__all__: list[str] = ["FlextPluginApi"]
