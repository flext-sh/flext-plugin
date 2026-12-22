"""Public plugin platform capabilities.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Protocol, runtime_checkable

from flext_plugin._protocols._services import FlextPluginProtocolsServicesPlugin

if TYPE_CHECKING:
    from collections.abc import Sequence


if TYPE_CHECKING:
    from flext_core import p

    from flext_plugin import t
    from flext_plugin._protocols import FlextPluginProtocolsPlugin


class FlextPluginProtocolsPlatform:
    """Structural public service boundary."""

    @runtime_checkable
    class PlatformService(Protocol):
        """Operations exposed directly by the MRO API."""

        @property
        def registry(self) -> p.Registry: ...

        def register_plugin(
            self, plugin: FlextPluginProtocolsPlugin.Instance
        ) -> p.Result[bool]: ...

        def unregister_plugin(self, plugin_name: str) -> p.Result[bool]: ...

        def fetch_plugin(
            self, plugin_name: str
        ) -> p.Result[FlextPluginProtocolsPlugin.Instance]: ...

        def fetch_plugin_status(self, plugin_name: str) -> p.Result[str]: ...

        def resolve_plugin_active(self, plugin_name: str) -> p.Result[bool]: ...

        def list_plugins(
            self,
        ) -> p.Result[Sequence[FlextPluginProtocolsPlugin.Instance]]: ...

        def discover_plugins(
            self, paths: Sequence[str]
        ) -> p.Result[Sequence[FlextPluginProtocolsPlugin.Instance]]: ...

        def load_plugin(
            self, plugin_path: str
        ) -> p.Result[FlextPluginProtocolsPlugin.Instance]: ...

        def execute_plugin(
            self,
            plugin_name: str,
            context: t.JsonMapping,
            execution_id: str | None = None,
        ) -> p.Result[FlextPluginProtocolsServicesPlugin.Run]: ...

        def execute(self) -> p.Result[FlextPluginProtocolsPlugin.Snapshot]: ...

        def fetch_execution(
            self, eid: str
        ) -> FlextPluginProtocolsServicesPlugin.Run | None: ...

        def list_executions(
            self,
        ) -> Sequence[FlextPluginProtocolsServicesPlugin.Run]: ...

        def list_running_executions(
            self,
        ) -> Sequence[FlextPluginProtocolsServicesPlugin.Run]: ...

        def cleanup_executions(self) -> int: ...

        @property
        def platform_status(self) -> t.JsonMapping: ...

        def start_hot_reload(self, paths: Sequence[str]) -> p.Result[bool]: ...

        def stop_hot_reload(self) -> p.Result[bool]: ...


__all__: list[str] = ["FlextPluginProtocolsPlatform"]
