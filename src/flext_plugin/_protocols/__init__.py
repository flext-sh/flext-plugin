# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Plugin. Protocols package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_plugin._protocols.base import FlextPluginProtocolsBase
    from flext_plugin._protocols.platform import FlextPluginProtocolsPlatform
    from flext_plugin._protocols.plugin import FlextPluginProtocolsPlugin
    from flext_plugin._protocols.services import FlextPluginProtocolsServices


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextPluginProtocolsBase": ".base",
    "FlextPluginProtocolsPlatform": ".platform",
    "FlextPluginProtocolsPlugin": ".plugin",
    "FlextPluginProtocolsServices": ".services",
}
__all__ = (
    "FlextPluginProtocolsBase",
    "FlextPluginProtocolsPlatform",
    "FlextPluginProtocolsPlugin",
    "FlextPluginProtocolsServices",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
