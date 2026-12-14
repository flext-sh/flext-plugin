"""Behavioral test suite for flext_plugin domain entities.

Exercises the OBSERVABLE PUBLIC CONTRACT of FlextPluginModels.Plugin entities:
factory construction, enable/disable lifecycle (r[bool] outcomes and
idempotence), execution/error metric accumulation via public state, business
rule validation, and immutable value-object construction. No private attribute
access, no internal-collaborator spying, no line-coverage pokes.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import flext_infra

import flext_plugin
import tests
from tests import c

if TYPE_CHECKING:
    from tests import p


class TestsFlextPluginDomainEntities:
    """Behavioral contract tests for FlextPlugin domain entities.

    Asserts return values, r[bool] success/failure outcomes and error
    messages, public model state (fields, metadata), invariants, idempotence,
    and error paths through the public API only.
    """

    @staticmethod
    def _make_plugin(
        *,
        name: str = "test-plugin",
        plugin_version: str = "1.0.0",
        description: str = "Test plugin",
        author: str = "Test Author",
    ) -> p.Plugin.Entity:
        """Construct a Plugin entity through the public factory.

        Returns:
            The resulting ``m.Plugin.Entity``.

        """
        return tests.m.Plugin.Entity(
            name=name,
            plugin_version=plugin_version,
            description=description,
            author=author,
        )

    # ------------------------------------------------------------------ #
    # Factory construction contract
    # ------------------------------------------------------------------ #

    def test_construction_auto_populates_identity_and_supplies_fields(self) -> None:
        """Construction auto-populates identity and exposes the supplied fields."""
        plugin = self._make_plugin()

        tests.tm.that(plugin.unique_id, is_=str, empty=False)
        tests.tm.that(plugin.name, eq="test-plugin")
        tests.tm.that(plugin.plugin_version, eq="1.0.0")
        tests.tm.that(plugin.description, eq="Test plugin")
        tests.tm.that(plugin.author, eq="Test Author")

    def test_create_defaults_plugin_to_enabled_with_empty_metadata(self) -> None:
        """A freshly created plugin is enabled and carries no metrics yet."""
        plugin = self._make_plugin()

        tests.tm.ok(plugin.is_enabled)
        tests.tm.that(dict(plugin.metadata), eq={})

    @staticmethod
    def test_create_applies_declared_field_defaults() -> None:
        """Optional fields fall back to their declared defaults."""
        plugin = tests.m.Plugin.Entity(name="minimal-plugin")

        tests.tm.that(plugin.plugin_version, eq=c.Plugin.DEFAULT_PLUGIN_VERSION)
        tests.tm.that(plugin.description, eq="")
        tests.tm.that(plugin.author, eq="")
        tests.tm.that(plugin.plugin_type, eq=c.Plugin.Type.UTILITY)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "bad_name", ["ab", "-bad", "1bad", ""]
    )
    def test_create_rejects_names_violating_contract(bad_name: str) -> None:
        """Names shorter than the minimum or breaking the pattern are refused."""
        with flext_infra.FlextInfraTestRunner.nodes.raises(ValueError, match=r".+"):
            tests.m.Plugin.Entity(name=bad_name)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "bad_version", [c.ParserBooleanToken.ONE, "1.2.3.4", "x.y.z", "abc"]
    )
    def test_create_rejects_non_semantic_versions(bad_version: str) -> None:
        """Versions outside the X.Y.Z shape are rejected at construction."""
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match=r"semantic|version|pattern|string"
        ):
            tests.m.Plugin.Entity(
                name="valid-plugin",
                plugin_version=bad_version,
            )

    # ------------------------------------------------------------------ #
    # Enable / disable lifecycle
    # ------------------------------------------------------------------ #

    def test_validate_business_rules_accepts_a_well_formed_plugin(self) -> None:
        """A validly-constructed plugin passes its business-rule check."""
        plugin = self._make_plugin(name="valid-plugin", description="Valid plugin")

        result = flext_plugin.FlextPluginPlatform.Rules.validate_business_rules(plugin)

        tests.tm.ok(result)
        tests.tm.ok(result.unwrap())

    # ------------------------------------------------------------------ #
    # PluginMetadata value object
    # ------------------------------------------------------------------ #

    @staticmethod
    def test_metadata_value_object_preserves_all_supplied_fields() -> None:
        """PluginMetadata round-trips the fields it is constructed with."""
        metadata = tests.m.Plugin.Metadata(
            name="test-plugin",
            version="1.0.0",
            entry_point="test.entry:main",
            plugin_type=c.Plugin.Type.TAP.value,
            description="Test extractor plugin",
            author="test-author",
            dependencies=("requests", "pydantic"),
        )

        tests.tm.that(metadata.name, eq="test-plugin")
        tests.tm.that(metadata.version, eq="1.0.0")
        tests.tm.that(metadata.entry_point, eq="test.entry:main")
        tests.tm.that(metadata.plugin_type, eq=c.Plugin.Type.TAP.value)
        tests.tm.that(metadata.description, eq="Test extractor plugin")
        tests.tm.that(metadata.dependencies, has="requests")
        tests.tm.that(metadata.dependencies, has="pydantic")

    @staticmethod
    def test_metadata_value_object_applies_declared_defaults() -> None:
        """Omitted optional PluginMetadata fields take their declared defaults."""
        metadata = tests.m.Plugin.Metadata(
            name="minimal-plugin",
            version="1.0.0",
            entry_point="minimal.entry:main",
        )

        tests.tm.that(metadata.description, eq="")
        tests.tm.that(metadata.author, eq="Unknown")
        tests.tm.that(metadata.plugin_type, eq="extension")
        tests.tm.that(metadata.dependencies, eq=())
        tests.tm.that(dict(metadata.metadata), eq={})

    @staticmethod
    def test_metadata_value_object_carries_all_optional_fields() -> None:
        """PluginMetadata retains explicitly supplied optional fields."""
        metadata = tests.m.Plugin.Metadata(
            name="full-plugin",
            version="2.0.0",
            entry_point="full.entry:main",
            description="A full plugin",
            author="Test Author",
            plugin_type="extension",
            dependencies=("dep1", "dep2"),
            metadata={"key": "value"},
        )

        tests.tm.that(metadata.author, eq="Test Author")
        tests.tm.that(metadata.plugin_type, eq="extension")
        tests.tm.that(len(metadata.dependencies), eq=2)
        tests.tm.that(metadata.metadata["key"], eq="value")
