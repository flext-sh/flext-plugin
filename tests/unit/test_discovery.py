"""Behavioral test suite for the plugin discovery public contract.

Exercises the observable contract of ``FlextPluginDiscovery`` (return values,
``r[T]`` outcomes, and public model state) without touching private
attributes, internal collaborators, or line-coverage pokes.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

import flext_infra

import tests
from tests import FlextPluginDiscovery, c, u

if TYPE_CHECKING:
    from collections.abc import Generator


class TestsFlextPluginDiscovery:
    """Behavioral tests for the plugin discovery public contract."""

    @flext_infra.FlextInfraTestRunner.nodes.fixture
    @staticmethod
    def discovery() -> FlextPluginDiscovery:
        """Provide a fresh discovery instance.

        Returns:
            The resulting ``FlextPluginDiscovery``.

        """
        return FlextPluginDiscovery()

    @flext_infra.FlextInfraTestRunner.nodes.fixture
    @staticmethod
    def plugin_tree() -> Generator[Path]:
        """Create a directory tree with two plugin files and ignored entries.

        Yields:
            Each ``Path``.

        """
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            (root / "alpha_plugin.py").write_text("PLUGIN = 'alpha'\n")
            (root / "beta_plugin.py").write_text("PLUGIN = 'beta'\n")
            # Underscore-prefixed and non-.py files must be ignored.
            (root / "_private.py").write_text("hidden = True\n")
            (root / "readme.txt").write_text("not a plugin\n")
            yield root

    # ------------------------------------------------------------------ #
    # discover_plugins                                                    #
    # ------------------------------------------------------------------ #

    @staticmethod
    def test_discover_plugins_empty_paths_succeeds_with_empty_result(
        discovery: FlextPluginDiscovery,
    ) -> None:
        """Empty path list yields a successful, empty discovery."""
        result = discovery.discover_plugins(paths=[])

        tests.tm.ok(result)
        tests.tm.that(list(result.unwrap()), eq=[])

    @staticmethod
    def test_discover_plugins_nonexistent_path_succeeds_without_files(
        discovery: FlextPluginDiscovery,
    ) -> None:
        """A nonexistent path contributes no filesystem plugins."""
        result = discovery.discover_plugins(paths=["/nonexistent/path"])

        tests.tm.ok(result)
        names = {data.name for data in result.unwrap()}
        tests.tm.that(names, lacks="path")

    @staticmethod
    def test_discover_plugins_finds_python_files_in_directory(
        discovery: FlextPluginDiscovery,
        plugin_tree: Path,
    ) -> None:
        """All public ``.py`` files under a directory are discovered."""
        result = discovery.discover_plugins(paths=[str(plugin_tree)])

        tests.tm.ok(result)
        names = {data.name for data in result.unwrap()}
        tests.tm.that({"alpha_plugin", "beta_plugin"} <= names, truth=True)

    @staticmethod
    def test_discover_plugins_ignores_private_and_non_python_files(
        discovery: FlextPluginDiscovery,
        plugin_tree: Path,
    ) -> None:
        """Underscore-prefixed and non-``.py`` entries are excluded."""
        result = discovery.discover_plugins(paths=[str(plugin_tree)])

        names = {data.name for data in result.unwrap()}
        tests.tm.that(names, lacks="_private")
        tests.tm.that(names, lacks="readme")

    @staticmethod
    def test_discover_plugins_populates_public_model_state(
        discovery: FlextPluginDiscovery,
        plugin_tree: Path,
    ) -> None:
        """Discovered filesystem plugins expose the documented field values."""
        result = discovery.discover_plugins(paths=[str(plugin_tree)])

        found = {
            data.name: data
            for data in result.unwrap()
            if data.name in {"alpha_plugin", "beta_plugin"}
        }
        alpha = found["alpha_plugin"]
        tests.tm.that(alpha.version, eq=c.Plugin.DEFAULT_PLUGIN_VERSION)
        tests.tm.that(alpha.discovery_type, eq=c.Plugin.DiscoveryTypeLiteral.FILE)
        tests.tm.that(
            alpha.discovery_method, eq=c.Plugin.DiscoveryMethodLiteral.FILE_SYSTEM
        )
        tests.tm.that(alpha.path.name, eq="alpha_plugin.py")

    @staticmethod
    def test_discover_plugins_deduplicates_repeated_paths(
        discovery: FlextPluginDiscovery,
        plugin_tree: Path,
    ) -> None:
        """Passing the same path twice does not yield duplicate plugin names."""
        result = discovery.discover_plugins(paths=[str(plugin_tree), str(plugin_tree)])

        discovered = [
            data.name
            for data in result.unwrap()
            if data.name in {"alpha_plugin", "beta_plugin"}
        ]
        tests.tm.that(sorted(discovered), eq=["alpha_plugin", "beta_plugin"])

    # ------------------------------------------------------------------ #
    # discover_plugin                                                     #
    # ------------------------------------------------------------------ #

    @staticmethod
    def test_discover_plugin_nonexistent_returns_failure(
        discovery: FlextPluginDiscovery,
    ) -> None:
        """Discovering an absent plugin fails with a descriptive error."""
        result = discovery.discover_plugin(plugin_path="/nonexistent/plugin")

        tests.tm.fail(result)
        tests.tm.that(str(result.error), has="/nonexistent/plugin")

    @staticmethod
    def test_discover_plugin_existing_file_returns_data(
        discovery: FlextPluginDiscovery,
        plugin_tree: Path,
    ) -> None:
        """A real plugin file resolves to populated discovery data."""
        result = discovery.discover_plugin(
            plugin_path=str(plugin_tree / "alpha_plugin.py"),
        )

        tests.tm.ok(result)
        data = result.unwrap()
        tests.tm.that(data.name, eq="alpha_plugin")
        tests.tm.that(data.discovery_type, eq=c.Plugin.DiscoveryTypeLiteral.FILE)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "discovery_mode", ["single", "multiple"]
    )
    def test_discovery_preserves_native_file_validation_failure(
        discovery: FlextPluginDiscovery,
        tmp_path: Path,
        discovery_mode: str,
    ) -> None:
        """Preserve native error details when a selected file is invalid."""
        plugin_file = tmp_path / "invalid.name.py"
        plugin_file.write_text('"""Invalid plugin identifier."""\n', encoding="utf-8")
        native = FlextPluginDiscovery.FileSystemStrategy(
            u.fetch_logger(__name__),
        ).discover([str(plugin_file)])
        tests.tm.fail(native)

        result = (
            discovery.discover_plugin(str(plugin_file))
            if discovery_mode == "single"
            else discovery.discover_plugins([str(plugin_file)])
        )

        tests.tm.fail(result)
        tests.tm.that(result.error, eq=native.error)
        tests.tm.that(result.error_code, eq=native.error_code)
        tests.tm.that(result.error_data, eq=native.error_data)
        exception = result.exception
        assert isinstance(exception, c.ValidationError)
        tests.tm.that(exception.errors()[0]["loc"], eq=("name",))
        tests.tm.that(exception.errors()[0]["input"], eq=plugin_file.stem)

    # ------------------------------------------------------------------ #
    # validate_plugin                                                     #
    # ------------------------------------------------------------------ #

    @staticmethod
    def test_validate_plugin_accepts_discovered_data(
        discovery: FlextPluginDiscovery,
        plugin_tree: Path,
    ) -> None:
        """Validation of a genuinely discovered plugin succeeds with ``True``."""
        discovered = discovery.discover_plugin(
            plugin_path=str(plugin_tree / "alpha_plugin.py"),
        ).unwrap()

        result = discovery.validate_plugin(plugin_data=discovered)

        tests.tm.ok(result)
        tests.tm.ok(result.unwrap())

    # ------------------------------------------------------------------ #
    # discover_python_plugins_in_directory                                #
    # ------------------------------------------------------------------ #

    @staticmethod
    def test_directory_scan_collects_only_public_python_files(
        plugin_tree: Path,
    ) -> None:
        """The recursive scanner returns one entry per public ``.py`` file."""
        seen: list[str] = []

        def collect(path: Path) -> str | None:
            seen.append(path.name)
            return path.stem

        results = FlextPluginDiscovery.discover_python_plugins_in_directory(
            plugin_tree,
            collect,
            u.fetch_logger(__name__),
        )

        tests.tm.that(set(results), eq=frozenset({"alpha_plugin", "beta_plugin"}))
        tests.tm.that(seen, lacks="_private.py")
        tests.tm.that(seen, lacks="readme.txt")

    @staticmethod
    def test_directory_scan_preserves_native_path_error(tmp_path: Path) -> None:
        """A selected file cannot become a successful empty directory scan."""
        plugin_file = tmp_path / "valid_plugin.py"
        plugin_file.write_text('"""Real plugin file."""\n', encoding="utf-8")

        with flext_infra.FlextInfraTestRunner.nodes.raises(
            NotADirectoryError
        ) as failure:
            FlextPluginDiscovery.discover_python_plugins_in_directory(
                plugin_file,
                Path.read_text,
                u.fetch_logger(__name__),
            )

        tests.tm.that(failure.value.filename, eq=str(plugin_file))
