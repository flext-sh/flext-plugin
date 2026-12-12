# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Plugin. Typings package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_plugin._typings.base import FlextPluginTypingsBase
    from flext_plugin._typings.events import FlextPluginTypingsEvents


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextPluginTypingsBase": ".base",
    "FlextPluginTypingsEvents": ".events",
}
__all__ = ("FlextPluginTypingsBase", "FlextPluginTypingsEvents")

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
