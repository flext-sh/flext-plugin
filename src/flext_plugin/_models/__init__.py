# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Plugin. Models package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_plugin._models.base import FlextPluginModelsBase
    from flext_plugin._models.plugin import FlextPluginModelsPlugin


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextPluginModelsBase": ".base",
    "FlextPluginModelsPlugin": ".plugin",
}
__all__ = ("FlextPluginModelsBase", "FlextPluginModelsPlugin")

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
