"""FLEXT Plugin Docker Integration Example.

This example demonstrates real-world plugin configuration with Docker
services integration.
Shows how to create production-ready plugins that work with Docker Compose services.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

import os
import socket
import sys
from typing import TYPE_CHECKING, Annotated, Final, override

from flext_cli import cli

import examples
import flext_plugin
from examples import m, p, s, t
from flext_plugin import FlextPluginModels

if TYPE_CHECKING:
    from collections.abc import Sequence


_AUTHOR: Final[str] = "FLEXT Team"


def check_service_availability(host: str, port: int, timeout: float = 5.0) -> bool:
    """Check whether a network service accepts a TCP connection.

    connect_ex() reports connection failure via its return code, not an
    exception, so no except-and-mask branch is needed here.

    Args:
        host: Hostname or address to probe.
        port: TCP port to probe.
        timeout: Seconds to wait for the connection.

    Returns:
        ``True`` when the service accepts the connection, ``False``
        otherwise.

    """
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(timeout)
        return sock.connect_ex((host, port)) == 0


def create_docker_postgres_plugin() -> tuple[
    FlextPluginModels.Plugin.Entity,
    t.JsonMapping,
]:
    """Create a Docker-compatible PostgreSQL plugin using domain library patterns.

    Returns:
        Tuple of the plugin entity and its Docker connection config
        mapping.

    """
    postgres_config: t.JsonMapping = {
        "host": "localhost",
        "port": 5432,
        "database": "flext_db",
        examples.c.ContextScope.USER: "flext",
        "password": os.environ.get("FLEXT_DEMO_POSTGRES_PASSWORD", "<demo>"),
        "ssl_mode": "prefer",
        "connection_timeout": 10,
        "max_connections": 20,
        "connection_pool": True,
    }
    postgres_plugin = FlextPluginModels.Plugin.Entity(
        name="docker-postgres-connector",
        plugin_version="1.0.0",
        description="PostgreSQL database connector for Docker environment",
        author=_AUTHOR,
        plugin_type=examples.c.Plugin.Type.DATABASE,
        is_enabled=True,
        metadata={"dependencies": ["psycopg2-binary"]},
    )
    return (postgres_plugin, postgres_config)


def create_docker_redis_plugin() -> tuple[
    FlextPluginModels.Plugin.Entity,
    t.JsonMapping,
]:
    """Create a Docker-compatible Redis plugin using domain library patterns.

    Returns:
        The resulting ``tuple[FlextPluginModels.Plugin.Entity, t.JsonMapping]``.

    """
    redis_config: t.JsonMapping = {
        "host": "localhost",
        "port": 6379,
        "password": os.environ.get("FLEXT_DEMO_REDIS_PASSWORD", "<demo>"),
        "db": 0,
        "decode_responses": True,
        "socket_timeout": 5,
        "socket_connect_timeout": 5,
        "socket_keepalive": True,
        "socket_keepalive_options": {str(socket.TCP_KEEPIDLE): 60},
        "health_check_interval": 30,
    }
    redis_plugin = FlextPluginModels.Plugin.Entity(
        name="docker-redis-cache",
        plugin_version="1.0.0",
        description="Redis cache connector for Docker environment",
        author=_AUTHOR,
        plugin_type=examples.c.Plugin.Type.DATABASE,
        is_enabled=True,
        metadata={"dependencies": ["redis"]},
    )
    return (redis_plugin, redis_config)


def create_docker_ldap_plugin() -> tuple[
    FlextPluginModels.Plugin.Entity,
    t.JsonMapping,
]:
    """Create a Docker-compatible LDAP plugin using domain library patterns.

    Returns:
        The resulting ``tuple[FlextPluginModels.Plugin.Entity, t.JsonMapping]``.

    """
    ldap_config: t.JsonMapping = {
        "host": "localhost",
        "port": 389,
        "use_ssl": False,
        "user_dn": "cn=flext_ldap_reader,dc=flext,dc=dev",
        "password": os.environ.get("FLEXT_DEMO_LDAP_PASSWORD", "<demo>"),
        "base_dn": "dc=flext,dc=dev",
        "search_timeout": 10,
        "connection_timeout": 5,
        "pool_size": 10,
        "pool_lifetime": 3600,
    }
    ldap_plugin = FlextPluginModels.Plugin.Entity(
        name="docker-ldap-directory",
        plugin_version="1.0.0",
        description="LDAP directory connector for Docker environment",
        author=_AUTHOR,
        plugin_type=examples.c.Plugin.Type.AUTHENTICATION,
        is_enabled=True,
        metadata={"dependencies": ["ldap3"]},
    )
    return (ldap_plugin, ldap_config)


def test_connections() -> bool:
    """Test connectivity to all Docker services and print a report.

    Returns:
        The resulting ``bool``.

    """
    services = [
        ("PostgreSQL", "localhost", 5432),
        ("Redis", "localhost", 6379),
        ("LDAP", "localhost", 389),
    ]
    cli.print("Service Connectivity Check")
    all_available = True
    for service_name, host, port in services:
        available = check_service_availability(host, port)
        status = "Available" if available else "Unavailable"
        cli.print(f"  {service_name} ({host}:{port}): {status}")
        if not available:
            all_available = False
    return all_available


class ExamplesFlextPluginDockerIntegrationCommand(s[bool]):
    """CLI command for the FLEXT Plugin Docker integration example."""

    test_connections: Annotated[
        bool,
        m.Field(
            default=False,
            description=(
                "Test connectivity to Docker services before creating plugins."
            ),
        ),
    ] = False

    @override
    def execute(self) -> p.Result[bool]:
        """Run the Docker integration smoke flow and return success/failure.

        Returns:
            Ok with ``True`` when every example plugin passes the
            business-rule validation, or Fail with the violated rule.

        """
        if self.test_connections:
            test_connections()
        postgres_plugin, _postgres_config = create_docker_postgres_plugin()
        redis_plugin, _redis_config = create_docker_redis_plugin()
        ldap_plugin, _ldap_config = create_docker_ldap_plugin()
        _ = flext_plugin.FlextPluginApi.fetch_global()
        for plugin in (postgres_plugin, redis_plugin, ldap_plugin):
            validation_result = (
                flext_plugin.FlextPluginPlatform.Rules.validate_business_rules(
                    plugin,
                )
            )
            if validation_result.failure:
                return examples.r[bool].from_failure(validation_result)
        return examples.r[bool].ok(value=True)


def _run_docker_integration_command(
    params: ExamplesFlextPluginDockerIntegrationCommand,
) -> p.Result[bool]:
    """Invoke the command's own ``execute``.

    Typed to satisfy the erased ``p.Cli.ResultRouteHandler`` callable
    (``params: ...``, so pyrefly cannot infer a bare lambda's parameter type
    from context).

    Returns:
        Ok with the command outcome, or Fail with its error.

    """
    return params.execute()


def main(args: Sequence[str] | None = None) -> int:
    """Run the Docker integration example CLI.

    Args:
        args: Command-line arguments; defaults to ``sys.argv[1:]``.

    Returns:
        Process exit code.

    """
    app = cli.create_app_with_common_params(
        name="flext-plugin-docker-integration",
        help_text="FLEXT Plugin Docker Integration Example",
    )
    cli.register_result_routes(
        app,
        [
            m.Cli.ResultCommandRoute(
                name="run",
                help_text="Create the example plugins and validate them.",
                model_cls=ExamplesFlextPluginDockerIntegrationCommand,
                handler=_run_docker_integration_command,
            ),
        ],
    )
    outcome = cli.execute_app(
        app,
        prog_name="flext-plugin-docker-integration",
        args=list(args) if args is not None else sys.argv[1:],
    )
    return cli.finalize_result(outcome)


if __name__ == "__main__":
    cli.exit(main())
