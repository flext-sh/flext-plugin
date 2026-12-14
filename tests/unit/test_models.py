"""Behavioral unit tests for FlextPluginModels.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import flext_infra

import flext_plugin
import tests
from tests import c


class TestsFlextPluginModelsUnit:
    """Behavioral contract tests for the plugin domain models."""

    # ---- Enum public contract -------------------------------------------

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("status", "expected_value"),
        [
            (c.Plugin.PluginStatus.UNKNOWN, "unknown"),
            (c.Plugin.PluginStatus.DISCOVERED, "discovered"),
            (c.Plugin.PluginStatus.LOADED, "loaded"),
            (c.Plugin.PluginStatus.ACTIVE, "active"),
            (c.Plugin.PluginStatus.INACTIVE, "inactive"),
            (c.Plugin.PluginStatus.LOADING, "loading"),
            (c.Plugin.PluginStatus.ERROR, "error"),
            (c.Plugin.PluginStatus.DISABLED, "disabled"),
            (c.Plugin.PluginStatus.HEALTHY, "healthy"),
            (c.Plugin.PluginStatus.UNHEALTHY, "unhealthy"),
        ],
    )
    def test_plugin_status_serialises_to_wire_value(
        status: c.Plugin.PluginStatus,
        expected_value: str,
    ) -> None:
        """Each status renders its documented lowercase wire string."""
        tests.tm.that(status.value, eq=expected_value)
        tests.tm.that(str(status), eq=expected_value)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "status",
        [
            c.Plugin.PluginStatus.ACTIVE,
            c.Plugin.PluginStatus.HEALTHY,
            c.Plugin.PluginStatus.LOADED,
        ],
    )
    def test_operational_statuses_classify_as_operational(
        status: c.Plugin.PluginStatus,
    ) -> None:
        """Operational statuses are reported operational and not error states."""
        tests.tm.that(c.Plugin.PluginStatus.get_operational_statuses(), has=status)
        tests.tm.ok(status.is_operational())
        tests.tm.fail(status.is_error_state())

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "status",
        [
            c.Plugin.PluginStatus.ERROR,
            c.Plugin.PluginStatus.UNHEALTHY,
            c.Plugin.PluginStatus.DISABLED,
        ],
    )
    def test_error_statuses_classify_as_error_state(
        status: c.Plugin.PluginStatus,
    ) -> None:
        """Error statuses report as error states and never as operational."""
        tests.tm.that(c.Plugin.PluginStatus.get_error_statuses(), has=status)
        tests.tm.ok(status.is_error_state())
        tests.tm.fail(status.is_operational())

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("plugin_type", "expected_value"),
        [
            (c.Plugin.Type.TAP, "tap"),
            (c.Plugin.Type.TARGET, "target"),
            (c.Plugin.Type.TRANSFORM, "transform"),
            (c.Plugin.Type.EXTENSION, "extension"),
            (c.Plugin.Type.SERVICE, "service"),
            (c.Plugin.Type.MIDDLEWARE, "middleware"),
            (c.Plugin.Type.TRANSFORMER, "transformer"),
            (c.Plugin.Type.UTILITY, "utility"),
            (c.Plugin.Type.CORE, "core"),
        ],
    )
    def test_plugin_type_serialises_to_wire_value(
        plugin_type: c.Plugin.Type,
        expected_value: str,
    ) -> None:
        """Plugin type members render their documented wire strings."""
        tests.tm.that(plugin_type.value, eq=expected_value)

    # ---- Entity construction & validation -------------------------------

    @staticmethod
    def test_entity_exposes_constructor_state_via_public_fields() -> None:
        """A constructed entity reflects supplied values through its public API."""
        plugin = tests.m.Plugin.Entity(
            name="test-plugin",
            plugin_version="1.2.3",
            plugin_type=c.Plugin.Type.UTILITY,
            is_enabled=True,
        )
        tests.tm.that(plugin.name, eq="test-plugin")
        tests.tm.that(plugin.plugin_version, eq="1.2.3")
        tests.tm.that(plugin.plugin_type is c.Plugin.Type.UTILITY, truth=True)
        tests.tm.ok(plugin.is_enabled)

    @staticmethod
    def test_entity_applies_documented_field_defaults() -> None:
        """Optional fields fall back to their documented defaults."""
        plugin = tests.m.Plugin.Entity(name="defaults-plugin")
        tests.tm.that(plugin.plugin_version, eq=c.Plugin.DEFAULT_PLUGIN_VERSION)
        tests.tm.that(plugin.description, eq="")
        tests.tm.that(plugin.author, eq="")
        tests.tm.that(plugin.plugin_type is c.Plugin.Type.UTILITY, truth=True)
        tests.tm.ok(plugin.is_enabled)
        tests.tm.that(dict(plugin.metadata), eq={})

    @staticmethod
    def test_entity_rejects_empty_name() -> None:
        """An empty name violates the name constraint and is refused."""
        with flext_infra.FlextInfraTestRunner.nodes.raises(ValueError, match=r".*"):
            tests.m.Plugin.Entity(name="", plugin_version="1.0.0")

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "bad_version",
        ["invalid-version", c.ParserBooleanToken.ONE, "1.0.0.0", "a.b.c", "x.y"],
    )
    def test_entity_rejects_non_semantic_version(bad_version: str) -> None:
        """Versions outside the X.Y[.Z] numeric form are refused."""
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match=r"semantic"
        ):
            tests.m.Plugin.Entity(name="test-plugin", plugin_version=bad_version)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "good_version", ["1.0.0", "10.20.30", "2.3.4"]
    )
    def test_entity_accepts_valid_semantic_versions(good_version: str) -> None:
        """Well-formed semantic versions are accepted verbatim."""
        plugin = tests.m.Plugin.Entity(name="ok-plugin", plugin_version=good_version)
        tests.tm.that(plugin.plugin_version, eq=good_version)

    # ---- Lifecycle behavior (r[T] contract) -----------------------------

    @staticmethod
    def test_validate_business_rules_passes_for_well_formed_entity() -> None:
        """A valid entity passes business-rule validation."""
        plugin = tests.m.Plugin.Entity(name="valid", plugin_version="1.0.0")
        result = flext_plugin.FlextPluginPlatform.Rules.validate_business_rules(plugin)
        tests.tm.ok(result)
        tests.tm.ok(result.unwrap())

    # ---- explicit-type construction -------------------------------------

    @staticmethod
    def test_create_factory_builds_validated_entity() -> None:
        """The create factory yields a fully validated entity."""
        plugin = tests.m.Plugin.Entity(
            name="factory-plugin",
            plugin_version="2.0.0",
            plugin_type=c.Plugin.Type.SERVICE,
        )
        tests.tm.that(plugin.name, eq="factory-plugin")
        tests.tm.that(plugin.plugin_version, eq="2.0.0")
        tests.tm.that(plugin.plugin_type is c.Plugin.Type.SERVICE, truth=True)

    # ---- PluginMetadata value object ------------------------------------

    @staticmethod
    def test_plugin_metadata_exposes_public_state() -> None:
        """Plugin metadata reflects supplied values through public fields."""
        metadata = tests.m.Plugin.Metadata(
            name="meta-plugin",
            version="1.0.0",
            entry_point="meta_plugin:main",
            author="Test Author",
            description="Test plugin description",
            plugin_type="extension",
        )
        tests.tm.that(metadata.name, eq="meta-plugin")
        tests.tm.that(metadata.version, eq="1.0.0")
        tests.tm.that(metadata.entry_point, eq="meta_plugin:main")
        tests.tm.that(metadata.author, eq="Test Author")
        tests.tm.that(metadata.description, eq="Test plugin description")

    @staticmethod
    def test_plugin_metadata_applies_documented_defaults() -> None:
        """Optional metadata fields fall back to documented defaults."""
        metadata = tests.m.Plugin.Metadata(
            name="meta-plugin",
            version="1.0.0",
            entry_point="meta_plugin:main",
        )
        tests.tm.that(metadata.description, eq="")
        tests.tm.that(metadata.author, eq="Unknown")
        tests.tm.that(metadata.plugin_type, eq="extension")
        tests.tm.that(tuple(metadata.dependencies), eq=())
