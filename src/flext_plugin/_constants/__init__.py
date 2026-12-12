# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Plugin. Constants package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_plugin._constants.api import FlextPluginConstantsApi
    from flext_plugin._constants.base import FlextPluginConstantsBase
    from flext_plugin._constants.config import FlextPluginConstantsConfig
    from flext_plugin._constants.plugin import FlextPluginConstantsPlugin


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextPluginConstantsApi": ".api",
    "FlextPluginConstantsBase": ".base",
    "FlextPluginConstantsConfig": ".config",
    "FlextPluginConstantsPlugin": ".plugin",
}
__all__ = (
    "FlextPluginConstantsApi",
    "FlextPluginConstantsBase",
    "FlextPluginConstantsConfig",
    "FlextPluginConstantsPlugin",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
