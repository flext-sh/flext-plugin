"""Plugin domain protocols for flext-plugin.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

from collections.abc import MutableMapping
from datetime import datetime
from typing import TYPE_CHECKING, Protocol, runtime_checkable

from flext_cli import FlextCliProtocols, p

from flext_plugin import c, t

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

    from flext_plugin._protocols._services import FlextPluginProtocolsServicesPlugin


if TYPE_CHECKING:
    from pathlib import Path


class FlextPluginProtocolsPlugin:
    """Namespace of the plugin-domain protocol contracts.

    Groups the discovery, loading, execution, security,
    hot-reload, monitoring, configuration, lifecycle, validation, and
    storage protocols plus the owned plugin and execution payload contracts.

    """

    @runtime_checkable
    class Instance(p.BaseModel, Protocol):
        """Owned plugin payload capabilities consumed by lifecycle services."""

        @property
        def name(self) -> str: ...

        @property
        def plugin_version(self) -> str: ...

        @property
        def is_enabled(self) -> bool: ...

        @property
        def metadata(self) -> t.JsonMapping: ...

    @runtime_checkable
    class Snapshot(Protocol):
        """Transport snapshot returned by platform execution."""

        @property
        def version(self) -> str: ...

        @property
        def plugins(self) -> t.JsonMapping: ...

    @runtime_checkable
    class Security(Protocol):
        """Protocol for plugin security operations."""

        def check_permissions(
            self,
            plugin_name: str,
            permissions: Sequence[str],
        ) -> bool:
            """Check whether a plugin has the specified permissions.

            Args:
                plugin_name: Name of the plugin to check.
                permissions: Permission identifiers to verify.

            Returns:
                ``True`` when the plugin holds all permissions, ``False``
                otherwise.

            """
            ...

        def get_security_level(self, plugin_name: str) -> str:
            """Fetch the security level of a plugin.

            Args:
                plugin_name: Name of the plugin to inspect.

            Returns:
                The security level assigned to the plugin.

            """
            ...

        def scan_plugin_security(self, plugin_path: str) -> t.JsonMapping:
            """Scan a plugin for security vulnerabilities.

            Args:
                plugin_path: Filesystem path of the plugin module.

            Returns:
                The scan findings payload.

            """
            ...

        def validate_plugin_security(
            self, plugin: (FlextPluginProtocolsPlugin.Entity)
        ) -> bool:
            """Validate plugin security compliance.

            Args:
                plugin: Plugin entity to validate.

            Returns:
                ``True`` when the plugin complies with security policy,
                ``False`` otherwise.

            """
            ...

    @runtime_checkable
    class HotReload(Protocol):
        """Protocol for hot reload operations."""

        def get_watched_paths(self) -> Sequence[str]:
            """List the currently watched paths.

            Returns:
                Paths watched for plugin changes.

            """
            ...

        def watching(self) -> bool:
            """Check whether changes are currently being watched.

            Returns:
                ``True`` when watching is active, ``False`` otherwise.

            """
            ...

        def reload_plugin(self, plugin_name: str) -> bool:
            """Reload a plugin.

            Args:
                plugin_name: Name of the plugin to reload.

            Returns:
                ``True`` when the plugin reloads, ``False`` otherwise.

            """
            ...

        def start_watching(self, paths: Sequence[str]) -> bool:
            """Start watching paths for plugin changes.

            Args:
                paths: Filesystem paths to watch.

            Returns:
                ``True`` when watching starts, ``False`` otherwise.

            """
            ...

        def stop_watching(self) -> bool:
            """Stop watching for plugin changes.

            Returns:
                ``True`` when watching stops, ``False`` otherwise.

            """
            ...

    @runtime_checkable
    class Monitoring(Protocol):
        """Protocol for plugin monitoring operations."""

        def fetch_plugin_health(self, plugin_name: str) -> t.JsonMapping:
            """Fetch the health status of a plugin.

            Args:
                plugin_name: Name of the plugin to inspect.

            Returns:
                The health status payload.

            """
            ...

        def fetch_plugin_metrics(self, plugin_name: str) -> t.JsonMapping:
            """Fetch metrics for a plugin.

            Args:
                plugin_name: Name of the plugin to inspect.

            Returns:
                The plugin metrics payload.

            """
            ...

        def monitoring(self, plugin_name: str) -> bool:
            """Check whether a plugin is being monitored.

            Args:
                plugin_name: Name of the plugin to check.

            Returns:
                ``True`` when the plugin is monitored, ``False`` otherwise.

            """
            ...

        def start_monitoring(self, plugin_name: str) -> bool:
            """Start monitoring a plugin.

            Args:
                plugin_name: Name of the plugin to monitor.

            Returns:
                ``True`` when monitoring starts, ``False`` otherwise.

            """
            ...

        def stop_monitoring(self, plugin_name: str) -> bool:
            """Stop monitoring a plugin.

            Args:
                plugin_name: Name of the plugin to stop monitoring.

            Returns:
                ``True`` when monitoring stops, ``False`` otherwise.

            """
            ...

    @runtime_checkable
    class Configuration(Protocol):
        """Protocol for plugin configuration operations."""

        def fetch_default_config(self, plugin_type: str) -> t.JsonValue:
            """Fetch the default configuration for a plugin type.

            Args:
                plugin_type: Plugin type whose defaults to fetch.

            Returns:
                The default configuration payload.

            """
            ...

        def load_config(self, plugin_name: str) -> t.JsonValue:
            """Load the configuration for a plugin.

            Args:
                plugin_name: Name of the plugin whose configuration to load.

            Returns:
                The plugin configuration payload.

            """
            ...

        def save_config(self, plugin_name: str, settings: t.JsonValue) -> bool:
            """Save the configuration for a plugin.

            Args:
                plugin_name: Name of the plugin to configure.
                settings: Configuration payload to persist.

            Returns:
                ``True`` when the configuration is saved, ``False``
                otherwise.

            """
            ...

        def validate_config(self, settings: t.JsonValue) -> bool:
            """Validate a plugin configuration payload.

            Args:
                settings: Configuration payload to validate.

            Returns:
                ``True`` when the payload is valid, ``False`` otherwise.

            """
            ...

    @runtime_checkable
    class Lifecycle(Protocol):
        """Protocol for plugin lifecycle operations."""

        def activate_plugin(self, plugin_name: str) -> bool:
            """Activate a plugin.

            Args:
                plugin_name: Name of the plugin to activate.

            Returns:
                ``True`` when the plugin activates, ``False`` otherwise.

            """
            ...

        def deactivate_plugin(self, plugin_name: str) -> bool:
            """Deactivate a plugin.

            Args:
                plugin_name: Name of the plugin to deactivate.

            Returns:
                ``True`` when the plugin deactivates, ``False`` otherwise.

            """
            ...

        def destroy_plugin(self, plugin_name: str) -> bool:
            """Destroy a plugin.

            Args:
                plugin_name: Name of the plugin to destroy.

            Returns:
                ``True`` when the plugin is destroyed, ``False`` otherwise.

            """
            ...

        def fetch_plugin_status(self, plugin_name: str) -> str:
            """Fetch the status of a plugin.

            Args:
                plugin_name: Name of the plugin to inspect.

            Returns:
                The status string of the plugin.

            """
            ...

        def initialize_plugin(self, plugin_name: str) -> bool:
            """Initialize a plugin.

            Args:
                plugin_name: Name of the plugin to initialize.

            Returns:
                ``True`` when the plugin initializes, ``False`` otherwise.

            """
            ...

        def list_plugin_statuses(self) -> Mapping[str, str]:
            """Fetch the status of every plugin.

            Returns:
                Mapping of plugin name to status string.

            """
            ...

    @runtime_checkable
    class Storage(Protocol):
        """Protocol for plugin storage operations."""

        def delete_plugin(self, plugin_name: str) -> bool:
            """Delete a stored plugin.

            Args:
                plugin_name: Name of the plugin to delete.

            Returns:
                ``True`` when the plugin is deleted, ``False`` otherwise.

            """
            ...

        def list_stored_plugins(self) -> Sequence[str]:
            """List all stored plugin names.

            Returns:
                Names of the stored plugins.

            """
            ...

        def plugin_exists(self, plugin_name: str) -> bool:
            """Check whether a plugin is stored.

            Args:
                plugin_name: Name of the plugin to check.

            Returns:
                ``True`` when the plugin is stored, ``False`` otherwise.

            """
            ...

        def retrieve_plugin(self, plugin_name: str) -> t.JsonValue | None:
            """Retrieve stored plugin data.

            Args:
                plugin_name: Name of the plugin to retrieve.

            Returns:
                The stored plugin payload, or ``None`` when nothing is
                stored under the name.

            """
            ...

        def store_plugin(self, plugin_data: t.JsonValue) -> bool:
            """Store plugin data.

            Args:
                plugin_data: Plugin payload to store.

            Returns:
                ``True`` when the payload is stored, ``False`` otherwise.

            """
            ...

    @runtime_checkable
    class DiscoveryStrategy(Protocol):
        """Strategy protocol for plugin discovery."""

        def discover(
            self,
            paths: Sequence[str],
        ) -> p.Result[Sequence[FlextPluginProtocolsPlugin.DiscoveryData]]:
            """Discover plugins using this strategy.

            Args:
                paths: Filesystem paths to scan for plugin modules.

            Returns:
                Ok with the discovery data records, or Fail with the
                discovery error.

            """
            ...

    @runtime_checkable
    class PortOptions(FlextCliProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        registry: p.Registry
        discovery: FlextPluginProtocolsServicesPlugin.Discovery | None
        loader: FlextPluginProtocolsServicesPlugin.Loader | None
        executor: FlextPluginProtocolsServicesPlugin.Executor | None
        executions: MutableMapping[str, FlextPluginProtocolsServicesPlugin.Run]

    @runtime_checkable
    class Entity(FlextCliProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        version: t.NonNegativeInt
        unique_id: t.NonEmptyStr

        @property
        def created_at(self) -> datetime:
            """Creation timestamp (configured timezone)."""
            ...

        updated_at: datetime | None

        @property
        def domain_events(self) -> Sequence[p.DomainEvent]:
            """List of uncommitted domain events for event sourcing."""
            ...

        name: str
        plugin_version: str
        description: str
        author: str
        plugin_type: c.Plugin.Type
        is_enabled: bool
        metadata: t.JsonMapping

    @runtime_checkable
    class Execution(FlextCliProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        plugin_name: str
        execution_id: str
        input_data: t.JsonMapping
        is_running: bool
        is_completed: bool
        success: bool
        error_message: str | None
        result: t.JsonMapping | None
        started_at: str | None
        completed_at: str | None

    @runtime_checkable
    class DiscoveryData(FlextCliProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def name(self) -> str:
            """Plugin unique identifier name."""
            ...

        @property
        def version(self) -> str:
            """Plugin semantic version (X.Y.Z)."""
            ...

        @property
        def path(self) -> Path:
            """File system path to plugin."""
            ...

        @property
        def discovery_type(self) -> str:
            """Type of discovered plugin."""
            ...

        @property
        def discovery_method(self) -> str:
            """Discovery method used."""
            ...

        @property
        def metadata(self) -> t.JsonMapping:
            """Extensible discovery metadata."""
            ...

    @runtime_checkable
    class Metadata(FlextCliProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def name(self) -> str:
            """Plugin unique identifier."""
            ...

        @property
        def version(self) -> str:
            """Plugin semantic version."""
            ...

        @property
        def description(self) -> str:
            """Plugin description."""
            ...

        @property
        def author(self) -> str:
            """Plugin author."""
            ...

        @property
        def plugin_type(self) -> str:
            """Type of plugin."""
            ...

        @property
        def entry_point(self) -> str:
            """Entry point for plugin."""
            ...

        @property
        def dependencies(self) -> tuple[str, ...]:
            """List of plugin dependencies."""
            ...

        @property
        def metadata(self) -> t.JsonMapping:
            """Additional metadata."""
            ...

    @runtime_checkable
    class Registry(FlextCliProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def version(self) -> str:
            """Registry schema version."""
            ...

        @property
        def plugins(self) -> t.JsonMapping:
            """Dictionary of registered plugins."""
            ...

        @property
        def last_updated(self) -> datetime:
            """Last update timestamp."""
            ...

        @property
        def created_at(self) -> datetime:
            """Registry creation timestamp."""
            ...


__all__: list[str] = ["FlextPluginProtocolsPlugin"]
