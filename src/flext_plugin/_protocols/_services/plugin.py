"""Own service capability contracts.

Copyright (c) 2026 FLEXT Team. All rights reserved.
src/flext_plugin/_protocols/_services/plugin
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING, Protocol, runtime_checkable

from flext_cli import p

from flext_plugin import t

if TYPE_CHECKING:
    from flext_plugin._protocols import FlextPluginProtocolsPlugin


class FlextPluginProtocolsServicesPlugin:
    """Own service capability contracts.

    Copyright (c) 2026 FLEXT Team. All rights reserved.
    src/flext_plugin/_protocols/_services/plugin
    SPDX-License-Identifier: MIT
    """

    @runtime_checkable
    class Discovery(Protocol):
        """Protocol for plugin discovery operations."""

        def discover_plugin(
            self, plugin_path: str
        ) -> p.Result[FlextPluginProtocolsPlugin.DiscoveryData]:
            """Discover a single plugin at the specified path.

            Args:
                plugin_path: Filesystem path of the plugin module.

            Returns:
                Ok with the discovery data, or Fail with the discovery error.

            """
            ...

        def discover_plugins(
            self,
            paths: Sequence[str],
        ) -> p.Result[Sequence[FlextPluginProtocolsPlugin.DiscoveryData]]:
            """Discover plugins at the given paths.

            Args:
                paths: Filesystem paths to scan for plugin modules.

            Returns:
                Ok with the discovery data records, or Fail with the
                discovery error.

            """
            ...

        def validate_plugin(
            self,
            plugin_data: FlextPluginProtocolsPlugin.DiscoveryData,
        ) -> p.Result[bool]:
            """Validate plugin discovery data.

            Args:
                plugin_data: Discovery data to validate.

            Returns:
                Ok with ``True`` when the data is valid, or Fail with the
                validation error.

            """
            ...

    @runtime_checkable
    class Executor(Protocol):
        """Protocol for plugin execution operations."""

        def execute_plugin(
            self,
            plugin_name: str,
            context: t.JsonMapping,
        ) -> p.Result[t.JsonMapping]:
            """Execute a plugin with the given context.

            Args:
                plugin_name: Name of the registered plugin to run.
                context: Input payload passed to the plugin entry point.

            Returns:
                Ok with the execution result payload, or Fail with the
                execution error.

            """
            ...

        def get_execution_status(self, execution_id: str) -> p.Result[str]:
            """Fetch the status of an execution.

            Args:
                execution_id: Identifier of the execution to inspect.

            Returns:
                Ok with the status string, or Fail when the execution is
                unknown.

            """
            ...

        def list_running_executions(self) -> Sequence[str]:
            """List all currently running execution ids.

            Returns:
                Identifiers of the currently running executions.

            """
            ...

        def stop_execution(self, execution_id: str) -> p.Result[bool]:
            """Stop a running execution.

            Args:
                execution_id: Identifier of the execution to stop.

            Returns:
                Ok with ``True`` when the execution stops, or Fail with
                the stop error.

            """
            ...

    @runtime_checkable
    class Loader(Protocol):
        """Protocol for plugin loading operations."""

        def get_loaded_plugins(self) -> Sequence[str]:
            """List the currently loaded plugin names.

            Returns:
                Names of all currently loaded plugins.

            """
            ...

        def plugin_loaded(self, plugin_name: str) -> bool:
            """Check whether a plugin is currently loaded.

            Args:
                plugin_name: Name of the plugin to check.

            Returns:
                ``True`` when the plugin is loaded, ``False`` otherwise.

            """
            ...

        def load_plugin(self, plugin_path: str) -> p.Result[t.JsonMapping]:
            """Load a plugin from the specified path.

            Args:
                plugin_path: Filesystem path of the plugin module.

            Returns:
                Ok with the plugin metadata, or Fail with the load error.

            """
            ...

        def unload_plugin(self, plugin_name: str) -> p.Result[bool]:
            """Unload a previously loaded plugin.

            Args:
                plugin_name: Name of the plugin to unload.

            Returns:
                Ok with ``True`` when the plugin is unloaded, or Fail with
                the unload error.

            """
            ...

    @runtime_checkable
    class Run(Protocol):
        """Observable execution record, independent of its concrete model."""

        @property
        def plugin_name(self) -> str: ...

        @property
        def execution_id(self) -> str: ...

        @property
        def input_data(self) -> t.JsonMapping: ...

        @property
        def is_running(self) -> bool: ...

        @property
        def is_completed(self) -> bool: ...

        @property
        def success(self) -> bool: ...

        @property
        def error_message(self) -> str | None: ...

        @property
        def result(self) -> t.JsonMapping | None: ...

        @property
        def started_at(self) -> str | None: ...

        @property
        def completed_at(self) -> str | None: ...


__all__: list[str] = ["FlextPluginProtocolsServicesPlugin"]
