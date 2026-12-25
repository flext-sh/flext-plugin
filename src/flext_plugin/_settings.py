"""FLEXT Plugin Settings - Plugin system settings management.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

from typing import ClassVar

from flext_cli import FlextCliSettings
from flext_core import FlextSettings, FlextSettingsConfig


class FlextPluginSettings(FlextCliSettings, FlextSettings):
    """Plugin system runtime settings.

    Extends the fleet settings kernel with the registered ``plugin``
    namespace so services resolve typed plugin configuration.

    """

    # Why: pydantic_settings is owned by flext-core; build SettingsConfigDict
    # through the public FlextSettingsConfig entry instead of importing the
    # third-party package directly (ENFORCE-070).
    model_config: ClassVar[FlextSettingsConfig.SettingsConfigDict] = (
        FlextSettingsConfig.SettingsConfigDict(
            env_prefix="FLEXT_PLUGIN_",
            extra="ignore",
        )
    )


settings: FlextPluginSettings
"""The process-wide validated settings singleton; resolved on first read."""


def __getattr__(name: str) -> FlextPluginSettings:
    """Resolve the settings singleton only when it is read.

    Returns:
        The validated process-wide singleton.

    Raises:
        AttributeError: For any other name.

    """
    if name == "settings":
        return FlextPluginSettings.fetch_global()
    raise AttributeError(name)


__all__: list[str] = ["FlextPluginSettings", "settings"]
