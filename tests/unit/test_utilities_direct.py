"""Behavioral tests for plugin-specific utilities.

Exercises the public contract of ``u.Plugin`` (``FlextPluginUtilities.Plugin``):
discovery, metadata extraction, file validation, and name validation.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from pathlib import Path

import flext_infra

import tests


class TestsFlextPluginUtilities:
    """Behavioral tests for plugin utility helpers."""

    @staticmethod
    def test_discover_plugins_fails_for_missing_directory() -> None:
        """discover_plugins() fails when the directory does not exist."""
        result = tests.u.Plugin.discover_plugin_metadata("/definitely/not/a/real/path")

        tests.tm.ok(result.failure)
        tests.tm.that((result.error or "").lower(), has="does not exist")

    @staticmethod
    def test_discover_plugins_finds_python_files(tmp_path: Path) -> None:
        """discover_plugins() returns metadata for valid Python plugin files."""
        (tmp_path / "alpha_plugin.py").write_text(
            '"""Alpha plugin."""\n__version__ = "2.0.0"\n',
            encoding="utf-8",
        )

        result = tests.u.Plugin.discover_plugin_metadata(tmp_path)

        tests.tm.ok(result.success)
        metadata_list = list(result.unwrap())
        tests.tm.that(len(metadata_list), eq=1)
        tests.tm.that(metadata_list[0].name, eq="alpha_plugin")
        tests.tm.that(metadata_list[0].version, eq="2.0.0")

    @staticmethod
    def test_discover_plugins_skips_private_files(tmp_path: Path) -> None:
        """discover_plugins() ignores underscore-prefixed Python files."""
        (tmp_path / "_private.py").write_text("x = 1", encoding="utf-8")
        (tmp_path / "public.py").write_text("x = 1", encoding="utf-8")

        result = tests.u.Plugin.discover_plugin_metadata(tmp_path)

        tests.tm.ok(result.success)
        names = {metadata.name for metadata in result.unwrap()}
        tests.tm.that(names, has="public")
        tests.tm.that(names, lacks="_private")

    @staticmethod
    def test_discover_plugins_skips_non_python_files(tmp_path: Path) -> None:
        """discover_plugins() ignores files without the .py extension."""
        (tmp_path / "readme.txt").write_text("hello", encoding="utf-8")

        result = tests.u.Plugin.discover_plugin_metadata(tmp_path)

        tests.tm.ok(result.success)
        tests.tm.that(list(result.unwrap()), eq=[])

    @staticmethod
    def test_extract_plugin_metadata_from_python_file(tmp_path: Path) -> None:
        """extract_plugin_metadata() reads version and docstring from a .py file."""
        plugin_path = tmp_path / "demo.py"
        plugin_path.write_text(
            '"""Demo plugin description."""\n__version__ = "1.2.3"\n',
            encoding="utf-8",
        )

        result = tests.u.Plugin.extract_plugin_metadata(plugin_path)

        tests.tm.ok(result.success)
        metadata = result.unwrap()
        tests.tm.that(metadata.name, eq="demo")
        tests.tm.that(metadata.version, eq="1.2.3")
        tests.tm.that(metadata.description, eq="Demo plugin description.")

    @staticmethod
    def test_extract_plugin_metadata_from_yaml_file(tmp_path: Path) -> None:
        """extract_plugin_metadata() builds metadata for non-Python files."""
        plugin_path = tmp_path / "config.yaml"
        plugin_path.write_text("key: value", encoding="utf-8")

        result = tests.u.Plugin.extract_plugin_metadata(plugin_path)

        tests.tm.ok(result.success)
        metadata = result.unwrap()
        tests.tm.that(metadata.name, eq="config")
        tests.tm.that(metadata.plugin_type, eq="extension")

    @staticmethod
    def test_extract_plugin_metadata_fails_for_missing_file() -> None:
        """extract_plugin_metadata() fails when the file does not exist."""
        result = tests.u.Plugin.extract_plugin_metadata(Path("/missing/file.py"))

        tests.tm.ok(result.failure)

    @staticmethod
    def test_validate_plugin_file_accepts_safe_python(tmp_path: Path) -> None:
        """validate_plugin_file() succeeds for safe Python files (no patterns)."""
        plugin_path = tmp_path / "safe.py"
        plugin_path.write_text("x = 1\n", encoding="utf-8")

        result = tests.u.Plugin.validate_plugin_file(plugin_path)

        tests.tm.ok(result.success)

    @staticmethod
    def test_validate_plugin_file_rejects_dangerous_python(
        tmp_path: Path,
    ) -> None:
        """validate_plugin_file() fails for Python files containing dangerous code."""
        plugin_path = tmp_path / "dangerous.py"
        plugin_path.write_text("exec('bad')\n", encoding="utf-8")

        result = tests.u.Plugin.validate_plugin_file(plugin_path)

        tests.tm.ok(result.failure)
        tests.tm.that((result.error or "").lower(), has="dangerous")

    @staticmethod
    def test_validate_plugin_file_rejects_non_python(tmp_path: Path) -> None:
        """validate_plugin_file() returns the precheck result for non-Python files."""
        plugin_path = tmp_path / "data.yaml"
        plugin_path.write_text("key: value", encoding="utf-8")

        result = tests.u.Plugin.validate_plugin_file(plugin_path)

        tests.tm.ok(result.success)

    @staticmethod
    def test_validate_plugin_file_fails_for_missing_file() -> None:
        """validate_plugin_file() fails when the file does not exist."""
        result = tests.u.Plugin.validate_plugin_file(Path("/missing/file.py"))

        tests.tm.ok(result.failure)

    @staticmethod
    def test_validate_plugin_name_accepts_valid_name() -> None:
        """validate_plugin_name() succeeds for valid plugin names."""
        result = tests.u.Plugin.validate_plugin_name("valid-plugin")

        tests.tm.ok(result.success)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "bad_name", ["123-invalid", "", "no spaces", "invalid!"]
    )
    def test_validate_plugin_name_rejects_invalid_names(bad_name: str) -> None:
        """validate_plugin_name() fails for names violating the pattern."""
        result = tests.u.Plugin.validate_plugin_name(bad_name)

        tests.tm.ok(result.failure)

    @staticmethod
    def test_validate_plugin_file_fails_for_oversized_file(
        tmp_path: Path,
    ) -> None:
        """validate_plugin_file() fails when the file exceeds the size limit."""
        plugin_path = tmp_path / "huge.py"
        plugin_path.write_text("x" * (101 * 1024 * 1024), encoding="utf-8")

        result = tests.u.Plugin.validate_plugin_file(plugin_path)

        tests.tm.ok(result.failure)
        tests.tm.that((result.error or "").lower(), has="too large")
