"""FLEXT Plugin Settings - Plugin system settings management.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

from typing import ClassVar

from flext_cli import FlextCliSettings
from flext_core import FlextSettings, t
from pydantic_settings import SettingsConfigDict


class FlextPluginSettings(FlextCliSettings, FlextSettings):
    """Plugin system runtime settings.

    Extends the fleet settings kernel with the registered ``plugin``
    namespace so services resolve typed plugin configuration.

    """

    # Why: pydantic_settings is owned by flext-core; route SettingsConfigDict
    # through the m facade instead of importing the third-party package
    # directly (ENFORCE-070).
    model_config: ClassVar[t.SettingsConfigDict] = SettingsConfigDict(
        env_prefix="FLEXT_PLUGIN_",
        extra="ignore",
    )


settings: FlextPluginSettings = FlextPluginSettings.fetch_global()
"""Pre-instantiated settings singleton: ``from flext_plugin import settings``."""

__all__: list[str] = ["FlextPluginSettings", "settings"]
