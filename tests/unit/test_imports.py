"""Behavioral tests for the flext_plugin public import contract.

The package promises a stable public surface through ``__all__``: the seven
``FlextPlugin*`` facades, the ``plugin`` alias, the short facade aliases
(``c``/``m``/``p``/``t``/``u`` and the re-exported ``flext_core`` kernel
aliases), and version metadata. These tests assert that contract as observable
behavior — every advertised name imports and resolves to a real object — rather
than poking module internals.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import sys

import flext_infra

import flext_plugin
import tests
from flext_plugin import (
    FlextPluginApi,
    FlextPluginConstants,
    FlextPluginModels,
    FlextPluginProtocols,
    FlextPluginSettings,
    FlextPluginTypes,
    FlextPluginUtilities,
)


class TestsFlextPluginImports:
    """Contract for the flext_plugin package public export surface."""

    @staticmethod
    def test_all_is_a_nonempty_tuple() -> None:
        """The package publishes an immutable, non-empty ``__all__`` contract."""
        tests.tm.that(flext_plugin.__all__, is_=tuple)
        tests.tm.ok(len(flext_plugin.__all__) > 0)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "public_name", list(flext_plugin.__all__)
    )
    def test_every_public_name_resolves(public_name: str) -> None:
        """Every name advertised in ``__all__`` is importable and non-None."""
        tests.tm.ok(hasattr(flext_plugin, public_name))
        tests.tm.ok(getattr(flext_plugin, public_name) is not None)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("facade_name", "expected"),
        [
            ("FlextPluginApi", FlextPluginApi),
            ("FlextPluginConstants", FlextPluginConstants),
            ("FlextPluginModels", FlextPluginModels),
            ("FlextPluginProtocols", FlextPluginProtocols),
            ("FlextPluginSettings", FlextPluginSettings),
            ("FlextPluginTypes", FlextPluginTypes),
            ("FlextPluginUtilities", FlextPluginUtilities),
        ],
    )
    def test_facade_classes_are_classes_and_stable(
        facade_name: str,
        expected: type,
    ) -> None:
        """Each ``FlextPlugin*`` facade is a class and a stable singleton."""
        resolved = getattr(flext_plugin, facade_name)
        tests.tm.ok(isinstance(resolved, type))
        tests.tm.ok(resolved is expected)

    @staticmethod
    def test_plugin_alias_is_the_api_facade() -> None:
        """The ``plugin`` alias is an instance of the ``FlextPluginApi`` facade."""
        tests.tm.ok(isinstance(flext_plugin.plugin, FlextPluginApi))

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "alias", ["c", "d", "e", "h", "m", "p", "r", "s", "t", "u", "x"]
    )
    def test_short_facade_aliases_are_exposed(alias: str) -> None:
        """Each short facade alias is published and resolves to an object."""
        tests.tm.ok(alias in flext_plugin.__all__)
        tests.tm.ok(getattr(flext_plugin, alias) is not None)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "version_attr",
        [
            "__version__",
            "__title__",
            "__description__",
            "__author__",
            "__license__",
            "__url__",
        ],
    )
    def test_version_metadata_is_non_empty_string(version_attr: str) -> None:
        """Version metadata is exposed as non-empty strings."""
        value = getattr(flext_plugin, version_attr)
        tests.tm.ok(isinstance(value, str))
        tests.tm.ok(len(value) > 0)

    @staticmethod
    def test_version_info_is_a_tuple() -> None:
        """``__version_info__`` is exposed as a tuple companion to the string."""
        tests.tm.that(flext_plugin.__version_info__, is_=tuple)

    @staticmethod
    def test_package_reimport_is_idempotent() -> None:
        """The package resolves to one stable module object in the import system."""
        tests.tm.ok(sys.modules["flext_plugin"] is flext_plugin)
