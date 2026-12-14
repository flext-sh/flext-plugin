"""Public plugin composition, registration, discovery, and loading contracts.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import flext_infra

import tests
from tests import c

if TYPE_CHECKING:
    from pathlib import Path


class TestsFlextPluginApi:
    """One explicitly composed graph per independent API instance."""

    @staticmethod
    def test_runtime_bootstrap_and_settings_reuse_core_contracts() -> None:
        """The service base selects its settings owner without copying its API."""
        supplied = tests.FlextPluginSettings()
        api = tests.FlextPluginApi(runtime_settings=supplied)
        runtime_settings: tests.p.Settings = api.settings
        tests.tm.that(api.settings_type is tests.FlextPluginSettings, truth=True)
        tests.tm.that(isinstance(runtime_settings, tests.p.Settings), truth=True)
        tests.tm.that(runtime_settings.model_dump(), eq=supplied.model_dump())

    @staticmethod
    def test_public_instance_exposes_the_structural_lifecycle_contract() -> None:
        """The composed public instance needs no concrete facade annotation."""
        public_api: tests.p.Plugin.PlatformService = tests.plugin
        tests.tm.that(
            isinstance(public_api, tests.p.Plugin.PlatformService), truth=True
        )
        tests.tm.ok(public_api.execute())

    @staticmethod
    def test_independent_apis_are_isolated() -> None:
        """Default composition never shares registered payloads implicitly."""
        first = tests.FlextPluginApi()
        second = tests.FlextPluginApi()
        payload = tests.m.Plugin.Entity(name="isolated-plugin")
        tests.tm.ok(first.register_plugin(payload))
        tests.tm.that(first.fetch_plugin(payload.name).value is payload, truth=True)
        tests.tm.fail(second.fetch_plugin(payload.name))
        tests.tm.that(second.list_plugins().value, eq=[])

    @staticmethod
    def test_explicit_registry_sharing_preserves_identity() -> None:
        """Only passing the same registry shares registration ownership."""
        first = tests.FlextPluginApi()
        second = tests.FlextPluginApi(registry=first.registry)
        payload = tests.m.Plugin.Entity(
            name="shared-plugin", metadata={"origin": "caller"}
        )
        tests.tm.ok(first.register_plugin(payload))
        tests.tm.that(second.fetch_plugin(payload.name).value is payload, truth=True)
        tests.tm.that(second.list_plugins().value[0] is payload, truth=True)
        tests.tm.ok(second.unregister_plugin(payload.name))
        tests.tm.fail(first.fetch_plugin(payload.name))

    @staticmethod
    def test_duplicate_identity_conflict_and_reregistration() -> None:
        """Conflicts cannot replace an entry; real removal makes the key reusable."""
        api = tests.FlextPluginApi()
        original = tests.m.Plugin.Entity(name="identity-plugin")
        conflict = tests.m.Plugin.Entity(name=original.name)
        tests.tm.ok(api.register_plugin(original))
        tests.tm.ok(api.register_plugin(original))
        tests.tm.fail(api.register_plugin(conflict))
        tests.tm.that(api.fetch_plugin(original.name).value is original, truth=True)
        tests.tm.that(len(api.list_plugins().value), eq=1)
        tests.tm.ok(api.unregister_plugin(original.name))
        tests.tm.fail(api.fetch_plugin(original.name))
        tests.tm.that(api.list_plugins().value, eq=[])
        tests.tm.ok(api.register_plugin(conflict))
        tests.tm.that(api.fetch_plugin(conflict.name).value is conflict, truth=True)

    @staticmethod
    def test_unknown_plugin_operations_fail() -> None:
        """Lookup, status, activation, and removal do not hide an absent entry."""
        api = tests.FlextPluginApi()
        tests.tm.fail(api.fetch_plugin("absent-plugin"))
        tests.tm.fail(api.fetch_plugin_status("absent-plugin"))
        tests.tm.fail(api.resolve_plugin_active("absent-plugin"))
        tests.tm.fail(api.unregister_plugin("absent-plugin"))

    @staticmethod
    def test_registry_payload_must_satisfy_plugin_contract() -> None:
        """A scalar stored through the kernel is not silently rebuilt as a plugin."""
        api = tests.FlextPluginApi()
        tests.tm.ok(
            api.registry.register_plugin(
                c.Plugin.REGISTRY_CATEGORY, "invalid-payload", "not a plugin"
            )
        )
        tests.tm.fail(api.fetch_plugin("invalid-payload"))
        tests.tm.fail(api.list_plugins())
        tests.tm.ok(api.unregister_plugin("invalid-payload"))
        tests.tm.that(api.list_plugins().value, eq=[])

    @staticmethod
    def test_service_registry_port_is_required_and_validated() -> None:
        """An uncomposed service cannot construct its missing collaborator."""
        tests.tm.fail(
            tests.u.validate_value(tests.FlextPluginPlatform.PluginPlatformService, {})
        )
        tests.tm.fail(
            tests.u.validate_value(
                tests.FlextPluginPlatform.PluginPlatformService, {"registry": "invalid"}
            )
        )

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "field_name", ["registry", "discovery", "loader", "executor"]
    )
    def test_service_port_assignment_is_validated(field_name: str) -> None:
        """Every public collaborator assignment validates before replacing its port."""
        api = tests.FlextPluginApi()
        original = getattr(api, field_name)
        with flext_infra.FlextInfraTestRunner.nodes.raises(c.ValidationError):
            setattr(api, field_name, "invalid")
        tests.tm.that(getattr(api, field_name) is original, truth=True)

    @staticmethod
    def test_ports_are_not_transport_payloads() -> None:
        """Collaborators remain excluded from serialization and schema."""
        api = tests.FlextPluginApi(
            discovery=tests.FlextPluginDiscovery(),
            loader=tests.u.Plugin.FilePluginLoader(),
            executor=tests.u.Plugin.EchoExecutor(),
        )
        dumped = api.model_dump()
        schema = tests.u.json_mapping_adapter().validate_python(api.model_json_schema())
        properties = tests.u.json_mapping_adapter().validate_python(
            schema["properties"]
        )
        for name in ("registry", "discovery", "loader", "executor"):
            tests.tm.that(name not in dumped, truth=True)
            tests.tm.that(name not in properties, truth=True)

    @staticmethod
    def test_real_discovery_registers_owned_payload(tmp_path: Path) -> None:
        """Discovery metadata is retained and canonical lookup returns its identity."""
        plugin_file = tmp_path / "found.py"
        plugin_file.write_text('"""Real discoverable plugin."""\n', encoding="utf-8")
        api = tests.FlextPluginApi(discovery=tests.FlextPluginDiscovery())
        discovered = tests.tm.ok(api.discover_plugins([str(tmp_path)]))
        payload = next(
            plugin for plugin in discovered if plugin.name == plugin_file.stem
        )
        tests.tm.that(payload.name, eq=plugin_file.stem)
        tests.tm.that(payload.plugin_version, eq=c.Plugin.DEFAULT_PLUGIN_VERSION)
        tests.tm.that(api.fetch_plugin(payload.name).value is payload, truth=True)
        tests.tm.ok(api.unregister_plugin(payload.name))
        tests.tm.fail(api.fetch_plugin(payload.name))

    @staticmethod
    def test_discovery_failure_does_not_create_entries(tmp_path: Path) -> None:
        """Keep the real file validation failure and leave the registry empty."""
        plugin_file = tmp_path / "invalid.name.py"
        plugin_file.write_text('"""Invalid plugin identifier."""\n', encoding="utf-8")
        api = tests.FlextPluginApi(discovery=tests.FlextPluginDiscovery())

        result = api.discover_plugins([str(plugin_file)])

        tests.tm.fail(result)
        exception = result.exception
        assert isinstance(exception, c.ValidationError)
        tests.tm.that(exception.errors()[0]["loc"], eq=("name",))
        tests.tm.that(exception.errors()[0]["input"], eq=plugin_file.stem)
        tests.tm.that(api.list_plugins().value, eq=[])

    @staticmethod
    def test_real_loader_preserves_domain_metadata(tmp_path: Path) -> None:
        """Loaded metadata and the original registered payload remain available."""
        plugin_file = tmp_path / "loaded.py"
        plugin_file.write_text('"""Real loadable plugin."""\n', encoding="utf-8")
        loader = tests.u.Plugin.FilePluginLoader()
        api = tests.FlextPluginApi(loader=loader)
        payload = tests.tm.ok(api.load_plugin(str(plugin_file)))
        tests.tm.that(payload.name, eq=plugin_file.stem)
        tests.tm.that(payload.plugin_version, eq=c.Plugin.DEFAULT_PLUGIN_VERSION)
        tests.tm.that(payload.metadata["path"], eq=str(plugin_file))
        tests.tm.that(loader.plugin_loaded(payload.name), truth=True)
        tests.tm.that(api.fetch_plugin(payload.name).value is payload, truth=True)

    @staticmethod
    def test_loader_failure_does_not_create_entries(tmp_path: Path) -> None:
        """A missing real file fails without leaving an entry in the registry."""
        api = tests.FlextPluginApi(loader=tests.u.Plugin.FilePluginLoader())
        tests.tm.fail(api.load_plugin(str(tmp_path / "missing.py")))
        tests.tm.that(api.list_plugins().value, eq=[])

    @staticmethod
    def test_loader_conflict_preserves_existing_payload(tmp_path: Path) -> None:
        """Loading another object under an owned name cannot replace its metadata."""
        plugin_file = tmp_path / "existing.py"
        plugin_file.write_text('"""Conflicting plugin file."""\n', encoding="utf-8")
        api = tests.FlextPluginApi(loader=tests.u.Plugin.FilePluginLoader())
        original = tests.m.Plugin.Entity(
            name=plugin_file.stem, metadata={"origin": "caller"}
        )
        tests.tm.ok(api.register_plugin(original))
        tests.tm.fail(api.load_plugin(str(plugin_file)))
        tests.tm.that(api.fetch_plugin(original.name).value is original, truth=True)
        tests.tm.that(
            api.fetch_plugin(original.name).value.metadata, eq=original.metadata
        )
