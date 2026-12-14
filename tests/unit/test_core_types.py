"""Behavioral test suite for flext-plugin core type definitions.

Validates the OBSERVABLE PUBLIC CONTRACT of the plugin constant enums and the
exception family: enum membership, string round-trips, membership frozensets,
status-classification behavior, and error construction. All assertions target
public behavior only.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import flext_infra

import tests
from tests import c

_Type = c.Plugin.Type
_Status = c.Plugin.PluginStatus


class TestsFlextPluginTypesCore:
    """Behavioral contract of c.Plugin.Type / PluginStatus enums and errors."""

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("member", "value"),
        [
            (_Type.TAP, "tap"),
            (_Type.TARGET, "target"),
            (_Type.TRANSFORM, "transform"),
            (_Type.UTILITY, "utility"),
            (_Type.SERVICE, "service"),
            (_Type.CORE, "core"),
        ],
    )
    def test_plugin_type_member_carries_its_string_value(
        member: c.Plugin.Type,
        value: str,
    ) -> None:
        """Each plugin-type member exposes its canonical lowercase string."""
        tests.tm.that(member.value, eq=value)
        tests.tm.that(member, eq=value)  # StrEnum equality with the raw string

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "value",
        ["tap", "target", "transform", "utility", "service", "core"],
    )
    def test_plugin_type_round_trips_from_string(value: str) -> None:
        """Constructing from a valid string yields the matching member back."""
        tests.tm.that(c.Plugin.Type(value).value, eq=value)

    @staticmethod
    def test_plugin_type_invalid_string_raises_value_error() -> None:
        """An unknown string is rejected with ValueError naming the input."""
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match=r"invalid_type"
        ):
            c.Plugin.Type("invalid_type")

    @staticmethod
    def test_plugin_type_membership_frozensets_partition_all_types() -> None:
        """The category frozensets are disjoint and union to ALL_PLUGIN_TYPES."""
        p = c.Plugin
        groups = [
            p.SINGER_PLUGIN_TYPES,
            p.ARCHITECTURE_PLUGIN_TYPES,
            p.INTEGRATION_PLUGIN_TYPES,
            p.UTILITY_PLUGIN_TYPES,
        ]
        union: frozenset[str] = frozenset[str]().union(*groups)
        tests.tm.that(union, eq=p.ALL_PLUGIN_TYPES)
        total = sum(len(g) for g in groups)
        tests.tm.that(total, eq=len(union))  # disjoint: no type in two categories

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "member", [_Type.TAP, _Type.TARGET, _Type.TRANSFORM]
    )
    def test_singer_types_belong_to_singer_group(member: c.Plugin.Type) -> None:
        """Singer plugin types are classified in the Singer frozenset."""
        tests.tm.that(c.Plugin.SINGER_PLUGIN_TYPES, has=member)
        tests.tm.that(c.Plugin.ALL_PLUGIN_TYPES, has=member)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("member", "value"),
        [
            (_Status.UNKNOWN, "unknown"),
            (_Status.DISCOVERED, "discovered"),
            (_Status.LOADED, "loaded"),
            (_Status.ACTIVE, "active"),
            (_Status.ERROR, "error"),
            (_Status.HEALTHY, "healthy"),
            (_Status.UNHEALTHY, "unhealthy"),
            (_Status.DISABLED, "disabled"),
        ],
    )
    def test_plugin_status_member_carries_its_string_value(
        member: c.Plugin.PluginStatus,
        value: str,
    ) -> None:
        """Each status member exposes its canonical lowercase string."""
        tests.tm.that(member.value, eq=value)
        tests.tm.that(c.Plugin.PluginStatus(value) is member, truth=True)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "member",
        [_Status.ERROR, _Status.UNHEALTHY, _Status.DISABLED],
    )
    def test_error_states_report_as_error_and_not_operational(
        member: c.Plugin.PluginStatus,
    ) -> None:
        """Error-class statuses classify as error and never operational."""
        tests.tm.ok(member.is_error_state())
        tests.tm.fail(member.is_operational())
        tests.tm.that(c.Plugin.PluginStatus.get_error_statuses(), has=member)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "member",
        [_Status.ACTIVE, _Status.HEALTHY, _Status.LOADED],
    )
    def test_operational_states_report_as_operational_and_not_error(
        member: c.Plugin.PluginStatus,
    ) -> None:
        """Operational statuses classify as operational and never error."""
        tests.tm.ok(member.is_operational())
        tests.tm.fail(member.is_error_state())
        tests.tm.that(c.Plugin.PluginStatus.get_operational_statuses(), has=member)

    @staticmethod
    def test_error_and_operational_status_sets_are_disjoint() -> None:
        """No status is simultaneously an error state and operational."""
        errors = c.Plugin.PluginStatus.get_error_statuses()
        operational = c.Plugin.PluginStatus.get_operational_statuses()
        tests.tm.that(errors.isdisjoint(operational), truth=True)

    @staticmethod
    def test_plugin_status_invalid_string_raises_value_error() -> None:
        """An unknown status string is rejected with ValueError."""
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match=r"not_a_status"
        ):
            c.Plugin.PluginStatus("not_a_status")

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("member", "value"),
        [
            (c.Plugin.DiscoveryTypeLiteral.FILE, "file"),
            (c.Plugin.DiscoveryTypeLiteral.DIRECTORY, "directory"),
            (c.Plugin.DiscoveryTypeLiteral.ENTRY_POINT, "entry_point"),
        ],
    )
    def test_discovery_type_literal_values(
        member: c.Plugin.DiscoveryTypeLiteral,
        value: str,
    ) -> None:
        """Discovery-type literals expose their canonical string values."""
        tests.tm.that(member.value, eq=value)

    @staticmethod
    def test_base_error_preserves_message_and_is_exception() -> None:
        """BaseError is raisable, carries its message, and is an Exception.

        Raises:
            BaseError: If plugin failed to load.

        """
        message = "plugin failed to load"
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            tests.e.BaseError, match=r"plugin failed to load"
        ) as excinfo:
            raise tests.e.BaseError(message)
        tests.tm.that(str(excinfo.value), has=message)
        tests.tm.that(excinfo.value, is_=Exception)
