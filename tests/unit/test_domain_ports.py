"""Behavioral tests for flext_plugin plugin discovery public contract.

Exercises the observable contract of ``FlextPluginDiscovery`` (the
``FlextPluginDiscovery`` facade): the ``r[T]`` outcomes of ``discover_plugin`` /
``discover_plugins``, the discovery-strategy contract, and the recursive
directory-walk promised by ``discover_python_plugins_in_directory``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING

import flext_infra

import tests
from flext_plugin.services import FlextPluginDiscovery
from tests import p, u

if TYPE_CHECKING:
    from pathlib import Path


class TestsFlextPluginDomainPorts:
    """Public-contract tests for the plugin discovery facade.

    All assertions target observable behavior: ``r[T]`` success/failure,
    returned sequences, and the directory-walk filtering rules. No private
    attribute or internal-collaborator access.
    """

    @flext_infra.FlextInfraTestRunner.nodes.fixture
    @staticmethod
    def logger() -> p.Logger:
        """Return a real logger for strategy/static-method construction."""
        return u.fetch_logger("tests.flext_plugin.discovery")

    @flext_infra.FlextInfraTestRunner.nodes.fixture
    @staticmethod
    def discovery() -> FlextPluginDiscovery:
        """Return a fresh discovery facade instance."""
        return FlextPluginDiscovery()

    @staticmethod
    def _make_tree(root: Path) -> None:
        """Materialize a nested plugin tree with names that test the filters."""
        (root / "alpha.py").write_text("value = 1", encoding="utf-8")
        (root / "_private.py").write_text("value = 1", encoding="utf-8")
        (root / "notes.txt").write_text("ignored", encoding="utf-8")
        package = root / "package"
        package.mkdir()
        (package / "beta.py").write_text("value = 2", encoding="utf-8")
        dunder = root / "__pycache_like__"
        dunder.mkdir()
        (dunder / "gamma.py").write_text("value = 3", encoding="utf-8")

    @staticmethod
    def _stem(path: Path) -> str:
        """Return the plugin candidate stem."""
        return path.stem

    @staticmethod
    def _name(path: Path) -> str:
        """Return the plugin candidate file name."""
        return path.name

    @staticmethod
    def _alpha_stem(path: Path) -> str | None:
        """Return the stem only for the alpha candidate."""
        return path.stem if path.stem == "alpha" else None

    # ------------------------------------------------------------------ #
    # discover_plugin — single-path fallible contract
    # ------------------------------------------------------------------ #

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "missing_path",
        [
            "definitely/not/here/nope_plugin.py",
            "/nonexistent/flext-plugin-absent-xyz.py",
            "unresolved-entry-point-name",
        ],
    )
    def test_discover_plugin_fails_when_nothing_resolves(
        discovery: FlextPluginDiscovery,
        missing_path: str,
    ) -> None:
        """An unresolvable path yields a failure result, never a raised error."""
        result = discovery.discover_plugin(missing_path)

        tests.tm.fail(result.success)
        tests.tm.that(result.error, is_=str)
        tests.tm.that(result.error, truth=True)

    @staticmethod
    def test_discover_plugin_failure_unwrap_raises(
        discovery: FlextPluginDiscovery,
    ) -> None:
        """Unwrapping a failed discovery raises rather than fabricating data."""
        result = discovery.discover_plugin("no/such/plugin_qwerty.py")

        tests.tm.fail(result.success)
        with flext_infra.FlextInfraTestRunner.nodes.raises(RuntimeError):
            result.unwrap()

    # ------------------------------------------------------------------ #
    # discover_plugins — multi-path aggregate contract
    # ------------------------------------------------------------------ #

    @staticmethod
    def test_discover_plugins_empty_input_succeeds_with_empty_sequence(
        discovery: FlextPluginDiscovery,
    ) -> None:
        """No search paths still succeeds and yields an empty sequence."""
        result = discovery.discover_plugins([])

        tests.tm.ok(result.success)
        tests.tm.that(list(result.unwrap()), eq=[])

    def test_discover_plugins_directory_returns_success_sequence(
        self,
        discovery: FlextPluginDiscovery,
        tmp_path: Path,
    ) -> None:
        """A real directory yields a success whose value is a sequence."""
        self._make_tree(tmp_path)

        result = discovery.discover_plugins([str(tmp_path)])

        tests.tm.ok(result.success)
        discovered = list(result.unwrap())
        # Names, when present, are unique (facade dedupes by plugin name).
        names = [item.name for item in discovered]
        tests.tm.that(len(names), eq=len(set(names)))

    @staticmethod
    def test_discover_plugins_is_idempotent_for_empty_input(
        discovery: FlextPluginDiscovery,
    ) -> None:
        """Repeated empty discovery produces the same observable outcome."""
        first = discovery.discover_plugins([])
        second = discovery.discover_plugins([])

        tests.tm.that(first.success is second.success is True, truth=True)
        tests.tm.that(list(first.unwrap()), eq=list(second.unwrap()))

    # ------------------------------------------------------------------ #
    # discover_python_plugins_in_directory — recursive walk + filters
    # ------------------------------------------------------------------ #

    def test_directory_walk_collects_non_underscore_python_files_recursively(
        self,
        logger: p.Logger,
        tmp_path: Path,
    ) -> None:
        """Walk recurses into plain packages and returns each discovered file."""
        self._make_tree(tmp_path)

        discovered = FlextPluginDiscovery.discover_python_plugins_in_directory(
            tmp_path,
            TestsFlextPluginDomainPorts._stem,
            logger,
        )

        tests.tm.that(sorted(discovered), eq=["alpha", "beta"])

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("filename", "expected_present"),
        [
            ("plain.py", True),
            ("_private.py", False),
            ("data.txt", False),
            ("README.md", False),
        ],
    )
    def test_directory_walk_filters_files_by_name_and_suffix(
        logger: p.Logger,
        tmp_path: Path,
        filename: str,
        *,
        expected_present: bool,
    ) -> None:
        """Only public ``*.py`` files reach the discover callback."""
        (tmp_path / filename).write_text("x = 1", encoding="utf-8")

        discovered = FlextPluginDiscovery.discover_python_plugins_in_directory(
            tmp_path,
            TestsFlextPluginDomainPorts._name,
            logger,
        )

        tests.tm.that((filename in discovered) is expected_present, truth=True)

    @staticmethod
    def test_directory_walk_skips_dunder_directories(
        logger: p.Logger,
        tmp_path: Path,
    ) -> None:
        """Files inside ``__dunder__`` directories are not descended into."""
        dunder = tmp_path / "__cache__"
        dunder.mkdir()
        (dunder / "hidden.py").write_text("x = 1", encoding="utf-8")

        discovered = FlextPluginDiscovery.discover_python_plugins_in_directory(
            tmp_path,
            TestsFlextPluginDomainPorts._stem,
            logger,
        )

        tests.tm.that(list(discovered), eq=[])

    @staticmethod
    def test_directory_walk_returns_empty_for_missing_directory(
        logger: p.Logger,
        tmp_path: Path,
    ) -> None:
        """An initially missing directory yields an empty result."""
        discovered = FlextPluginDiscovery.discover_python_plugins_in_directory(
            tmp_path / "does-not-exist",
            TestsFlextPluginDomainPorts._stem,
            logger,
        )

        tests.tm.that(list(discovered), eq=[])

    @staticmethod
    def test_directory_walk_drops_none_from_callback(
        logger: p.Logger,
        tmp_path: Path,
    ) -> None:
        """A callback returning ``None`` contributes nothing to the result."""
        (tmp_path / "alpha.py").write_text("x = 1", encoding="utf-8")
        (tmp_path / "beta.py").write_text("x = 1", encoding="utf-8")

        discovered = FlextPluginDiscovery.discover_python_plugins_in_directory(
            tmp_path,
            TestsFlextPluginDomainPorts._alpha_stem,
            logger,
        )

        tests.tm.that(list(discovered), eq=["alpha"])

    # ------------------------------------------------------------------ #
    # Strategy contract — both concrete strategies honor r[Sequence]
    # ------------------------------------------------------------------ #

    @staticmethod
    def test_filesystem_strategy_empty_paths_succeeds_empty(
        logger: p.Logger,
    ) -> None:
        """File-system strategy with no paths succeeds with an empty sequence."""
        strategy = FlextPluginDiscovery.FileSystemStrategy(logger)

        result = strategy.discover([])

        tests.tm.ok(result.success)
        tests.tm.that(list(result.unwrap()), eq=[])

    @staticmethod
    def test_filesystem_strategy_ignores_blank_path_entries(
        logger: p.Logger,
    ) -> None:
        """Blank path strings are skipped rather than treated as the cwd."""
        strategy = FlextPluginDiscovery.FileSystemStrategy(logger)

        result = strategy.discover(["   "])

        tests.tm.ok(result.success)
        tests.tm.that(list(result.unwrap()), eq=[])

    @staticmethod
    def test_entry_point_strategy_returns_success_sequence(
        logger: p.Logger,
    ) -> None:
        """Entry-point strategy always succeeds with a sequence value."""
        strategy = FlextPluginDiscovery.EntryPointStrategy(logger)

        result = strategy.discover([])

        tests.tm.ok(result.success)
        tests.tm.that(list(result.unwrap()), eq=list(result.unwrap()))

    @staticmethod
    def test_entry_point_strategy_ignores_supplied_paths(
        logger: p.Logger,
    ) -> None:
        """Entry-point discovery ignores paths: same output regardless of input."""
        strategy = FlextPluginDiscovery.EntryPointStrategy(logger)

        with_paths: Sequence[str] = ["some/path", "another"]
        ignored = strategy.discover(with_paths)
        empty = strategy.discover([])

        tests.tm.that(ignored.success is empty.success is True, truth=True)
        tests.tm.that(list(ignored.unwrap()), eq=list(empty.unwrap()))
