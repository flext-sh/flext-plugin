"""Unit tests for FlextPluginConstants.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import flext_infra

import tests
from tests import c


class TestsFlextPluginConstantsUnit:
    """Behavioral contract tests for FlextPluginConstants."""

    @staticmethod
    def test_category_types_are_nonempty_frozensets() -> None:
        """Each plugin-type category exposes a non-empty immutable frozenset."""
        categories = (
            c.Plugin.SINGER_PLUGIN_TYPES,
            c.Plugin.ARCHITECTURE_PLUGIN_TYPES,
            c.Plugin.INTEGRATION_PLUGIN_TYPES,
            c.Plugin.UTILITY_PLUGIN_TYPES,
            c.Plugin.ALL_PLUGIN_TYPES,
        )
        for category in categories:
            tests.tm.that(category, is_=frozenset)
            tests.tm.that(len(category) > 0, truth=True)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("category", "expected_values"),
        [
            (c.Plugin.SINGER_PLUGIN_TYPES, {"tap", "target", "transform"}),
            (
                c.Plugin.ARCHITECTURE_PLUGIN_TYPES,
                {"addon", "core", "language", "theme"},
            ),
            (
                c.Plugin.INTEGRATION_PLUGIN_TYPES,
                {
                    "api",
                    "authentication",
                    "authorization",
                    "database",
                    "middleware",
                    "notification",
                    "service",
                },
            ),
            (
                c.Plugin.UTILITY_PLUGIN_TYPES,
                {"extension", "handler", "processor", "tool", "transformer", "utility"},
            ),
        ],
    )
    def test_category_exact_membership(
        category: frozenset[c.Plugin.Type],
        expected_values: set[str],
    ) -> None:
        """Each category contains exactly its documented plugin type values."""
        tests.tm.that(
            {member.value for member in category}, eq=frozenset(expected_values)
        )

    @staticmethod
    def test_all_types_is_disjoint_union_of_categories() -> None:
        """ALL_PLUGIN_TYPES equals the exact union of the four disjoint categories."""
        singer = c.Plugin.SINGER_PLUGIN_TYPES
        arch = c.Plugin.ARCHITECTURE_PLUGIN_TYPES
        integration = c.Plugin.INTEGRATION_PLUGIN_TYPES
        utility = c.Plugin.UTILITY_PLUGIN_TYPES

        union = singer | arch | integration | utility
        tests.tm.that(union, eq=c.Plugin.ALL_PLUGIN_TYPES)
        # A disjoint union preserves total cardinality (no overlap, no loss).
        tests.tm.that(
            len(union),
            eq=len(singer) + len(arch) + len(integration) + len(utility),
        )

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("left", "right"),
        [
            (c.Plugin.SINGER_PLUGIN_TYPES, c.Plugin.ARCHITECTURE_PLUGIN_TYPES),
            (c.Plugin.SINGER_PLUGIN_TYPES, c.Plugin.INTEGRATION_PLUGIN_TYPES),
            (c.Plugin.SINGER_PLUGIN_TYPES, c.Plugin.UTILITY_PLUGIN_TYPES),
            (c.Plugin.ARCHITECTURE_PLUGIN_TYPES, c.Plugin.INTEGRATION_PLUGIN_TYPES),
            (c.Plugin.ARCHITECTURE_PLUGIN_TYPES, c.Plugin.UTILITY_PLUGIN_TYPES),
            (c.Plugin.INTEGRATION_PLUGIN_TYPES, c.Plugin.UTILITY_PLUGIN_TYPES),
        ],
    )
    def test_categories_are_pairwise_disjoint(
        left: frozenset[c.Plugin.Type],
        right: frozenset[c.Plugin.Type],
    ) -> None:
        """No plugin type belongs to more than one category."""
        tests.tm.that(left.isdisjoint(right), truth=True)
        tests.tm.that(left.issubset(c.Plugin.ALL_PLUGIN_TYPES), truth=True)
        tests.tm.that(right.issubset(c.Plugin.ALL_PLUGIN_TYPES), truth=True)

    @staticmethod
    def test_file_constants_removed_from_contract() -> None:
        """The legacy file-extension constant namespace is no longer exposed."""
        tests.tm.fail(hasattr(c.Plugin, "Files"))
