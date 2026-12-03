"""Base protocol facade for flext-plugin.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from flext_cli import FlextCliProtocols


class FlextPluginProtocolsBase:
    """Base protocol facade for flext-plugin."""

    @runtime_checkable
    class Version(FlextCliProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def default(self) -> str:
            """Default plugin version string."""
            ...

        @property
        def pattern(self) -> str:
            """Regex validating a semantic version."""
            ...

    @runtime_checkable
    class NameValidation(FlextCliProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def min_length(self) -> int:
            """Minimum plugin name length."""
            ...

        @property
        def max_length(self) -> int:
            """Maximum plugin name length."""
            ...

        @property
        def pattern(self) -> str:
            """Regex validating a plugin name."""
            ...

    @runtime_checkable
    class DescriptionValidation(FlextCliProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def max_length(self) -> int:
            """Maximum plugin description length."""
            ...

    @runtime_checkable
    class AuthorValidation(FlextCliProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def max_length(self) -> int:
            """Maximum author string length."""
            ...

    @runtime_checkable
    class DocstringValidation(FlextCliProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def pattern(self) -> str:
            """Regex extracting the first triple-quoted docstring."""
            ...

    @runtime_checkable
    class Validation(FlextCliProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def name(self) -> FlextPluginProtocolsBase.NameValidation:
            """Plugin name validation thresholds."""
            ...

        @property
        def description(self) -> FlextPluginProtocolsBase.DescriptionValidation:
            """Plugin description validation thresholds."""
            ...

        @property
        def author(self) -> FlextPluginProtocolsBase.AuthorValidation:
            """Plugin author validation thresholds."""
            ...

        @property
        def docstring(self) -> FlextPluginProtocolsBase.DocstringValidation:
            """Plugin docstring extraction rules."""
            ...

    @runtime_checkable
    class Files(FlextCliProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def python_extension(self) -> str:
            """Python source file extension."""
            ...

        @property
        def yaml_extension(self) -> str:
            """YAML file extension."""
            ...

        @property
        def json_extension(self) -> str:
            """JSON file extension."""
            ...

        @property
        def toml_extension(self) -> str:
            """TOML file extension."""
            ...

        @property
        def default_plugin_dir(self) -> str:
            """Default plugin directory."""
            ...

        @property
        def default_cache_dir(self) -> str:
            """Default plugin cache directory."""
            ...

    @runtime_checkable
    class Plugin(FlextCliProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def version(self) -> FlextPluginProtocolsBase.Version:
            """Plugin version defaults and validation."""
            ...

        @property
        def validation(self) -> FlextPluginProtocolsBase.Validation:
            """Plugin validation rule namespace."""
            ...

        @property
        def files(self) -> FlextPluginProtocolsBase.Files:
            """Plugin file and directory defaults."""
            ...


__all__: list[str] = ["FlextPluginProtocolsBase"]
