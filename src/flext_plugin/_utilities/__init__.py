# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Plugin. Utilities package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_plugin._utilities.base import FlextPluginUtilitiesBase
    from flext_plugin._utilities.implementations import FlextPluginImplementations
    from flext_plugin._utilities.metadata import FlextPluginUtilitiesMetadata
    from flext_plugin._utilities.plugin_platform import FlextPluginPlatform


__all__: tuple[str, ...] = (
    "FlextPluginImplementations",
    "FlextPluginPlatform",
    "FlextPluginUtilitiesBase",
    "FlextPluginUtilitiesMetadata",
)

install_lazy_exports(
    __name__,
    globals(),
    {
        "FlextPluginImplementations": ".implementations",
        "FlextPluginPlatform": ".plugin_platform",
        "FlextPluginUtilitiesBase": ".base",
        "FlextPluginUtilitiesMetadata": ".metadata",
    },
    public_exports=__all__,
    deferred_members=(
        "FlextPluginImplementations",
        "FlextPluginPlatform",
        "FlextPluginUtilitiesMetadata",
    ),
)
