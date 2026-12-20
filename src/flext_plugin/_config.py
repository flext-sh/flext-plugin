"""FlextPluginConfig — frozen, validated config singleton for flext-plugin.

The business rules in ``config/plugin.yaml`` are validated at construction
and exposed under ``config.Plugin``. The distribution projects that same
authored YAML into the installed package's config directory.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING, ClassVar

from flext_cli import FlextCliConfig
from flext_core import FlextSettings
from pydantic import Field

from flext_plugin import FlextPluginModelsConfig

if TYPE_CHECKING:
    from typing import Self

    from pydantic import BaseModel, JsonValue


class FlextPluginConfig(FlextSettings, FlextCliConfig):
    """Plugin config auto-loaded from ``config/*.yaml`` and validated via models.

    MRO carries ``FlextSettings`` FIRST (ENFORCE-042); the class stays a frozen,
    YAML-validated config singleton.
    """

    CONFIG_FILENAMES: ClassVar[tuple[str, ...]] = ("plugin.yaml",)

    Plugin: FlextPluginModelsConfig.Plugin = Field(
        description="Validated plugin business-rule config namespace.",
    )

    # Preserve the canonical generated allocation contract while inherited
    # Pydantic construction validates the declared namespace.
    def __new__(cls, **kwargs: JsonValue | BaseModel) -> Self:
        """Allocate a fresh frozen-config instance without singleton sharing.

        Returns:
            The resulting ``Self``.

        """
        _ = kwargs
        return object.__new__(cls)


config: FlextPluginConfig
"""The process-wide frozen config singleton; resolved on first read."""


def __getattr__(name: str) -> FlextPluginConfig:
    """Resolve the config singleton only when it is read.

    Returns:
        The validated process-wide singleton.

    Raises:
        AttributeError: For any other name.

    """
    if name == "config":
        return FlextPluginConfig.fetch_global()
    raise AttributeError(name)


__all__: list[str] = ["FlextPluginConfig", "config"]
