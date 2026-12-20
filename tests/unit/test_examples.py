"""Behavioral contract tests for the shipped example scripts.

The examples under ``examples/`` are executable documentation. Their public
contract is: running them terminates successfully (exit code 0) and emits no
runtime error to stderr. These tests exercise that contract end-to-end through
the process boundary, asserting only observable outcomes (exit code, stderr
cleanliness, stdout content) — never internal implementation details.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import sys
from pathlib import Path

import flext_infra

import tests
from tests import u


def _examples_dir() -> Path:
    return Path(__file__).resolve().parents[2] / "examples"


class TestsFlextPluginExamples:
    """Observable contract of the example scripts run as processes."""

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("module", "args"),
        [
            flext_infra.FlextInfraTestRunner.nodes.param(
                "examples.basic_plugin", (), id="basic-plugin"
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                "examples.plugin_configuration",
                (),
                id="plugin-configuration",
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                "examples.docker_integration",
                ("run",),
                id="docker-integration-run",
            ),
        ],
    )
    def test_example_script_runs_to_success(
        module: str,
        args: tuple[str, ...],
    ) -> None:
        """Each example exits 0 and emits no traceback to stderr."""
        result = u.Cli.run(
            [sys.executable, "-m", module, *args],
            tests.m.Cli.RunRequest(
                cwd=_examples_dir().parent,
                remove_env_keys=("PYTHONPATH",),
                check=False,
            ),
        )

        tests.tm.ok(result)
        output = result.value
        tests.tm.ok(u.Cli.process_succeeded(output.outcome))
        tests.tm.that(output.stderr, lacks="Traceback (most recent call last)")

    @staticmethod
    def test_unknown_example_path_fails_with_nonzero_exit() -> None:
        """Running a non-existent example surfaces a failure, not silent success."""
        missing_path = _examples_dir() / "does_not_exist.py"
        result = u.Cli.run(
            [sys.executable, str(missing_path)],
            tests.m.Cli.RunRequest(cwd=_examples_dir().parent, check=False),
        )

        tests.tm.ok(result)
        tests.tm.that(result.value.outcome.raw_return_code, ne=0)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_docker_integration_reports_service_connectivity() -> None:
        """With connection testing, the docker example prints a connectivity report."""
        result = u.Cli.run(
            [
                sys.executable,
                "-m",
                "examples.docker_integration",
                "run",
                "--test-connections",
            ],
            tests.m.Cli.RunRequest(
                cwd=_examples_dir().parent,
                remove_env_keys=("PYTHONPATH",),
                check=False,
            ),
        )

        tests.tm.ok(result)
        tests.tm.ok(u.Cli.process_succeeded(result.value.outcome))
        output = result.value.stdout
        tests.tm.that(output, has="Service Connectivity Check")
        tests.tm.that("Available" in output or "Unavailable" in output, truth=True)
        tests.tm.that(output, lacks="Skipped")
