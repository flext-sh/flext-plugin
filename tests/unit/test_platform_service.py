"""Public plugin execution, state reporting, and failure lifecycle scenarios.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING, override

import flext_infra

import tests
from tests import c

if TYPE_CHECKING:
    from pathlib import Path

    from tests import p, t


class TestsFlextPluginPlatformService:
    """The API executes the inherited service rather than a separate platform."""

    @staticmethod
    def test_execution_model_defaults_come_from_its_owner() -> None:
        """Execution state and generated identifiers belong to the existing model."""
        first = tests.m.Plugin.Execution(
            plugin_name="execution-plugin", input_data={"x": 1}
        )
        second = tests.m.Plugin.Execution(plugin_name=first.plugin_name, input_data={})
        tests.tm.that(first.execution_id, truth=True)
        tests.tm.that(second.execution_id, truth=True)
        tests.tm.that(first.execution_id != second.execution_id, truth=True)
        tests.tm.that(first.input_data, eq={"x": 1})
        for field_name in ("is_running", "is_completed", "success"):
            tests.tm.that(
                first.model_dump()[field_name],
                eq=tests.m.Plugin.Execution.model_fields[field_name].default,
            )

    @staticmethod
    def test_a_raising_executor_never_leaves_a_running_record() -> None:
        """The original exception escapes and the record states how it ended."""

        class RaisingExecutor(tests.u.Plugin.EchoExecutor):
            """Executor whose plugin code raises."""

            @override
            def execute_plugin(
                self, plugin_name: str, context: t.JsonMapping
            ) -> p.Result[t.JsonMapping]:
                msg = f"{plugin_name} crashed"
                raise RuntimeError(msg)

        api = tests.FlextPluginApi(executor=RaisingExecutor())
        payload = tests.m.Plugin.Entity(name="raising-plugin")
        tests.tm.ok(api.register_plugin(payload))
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            RuntimeError, match="raising-plugin crashed"
        ):
            api.execute_plugin(payload.name, {}, execution_id="raised")
        record = tests.tm.not_none(api.fetch_execution("raised"))
        tests.tm.that(api.list_running_executions(), eq=[])
        tests.tm.ok(record.is_completed)
        tests.tm.fail(record.success)
        tests.tm.that(record.error_message, eq="raising-plugin crashed")

    @staticmethod
    def test_execution_honors_explicit_id_and_records_completed_state() -> None:
        """A real executor run owns timestamps, result, identity, and cleanup."""
        api = tests.FlextPluginApi(executor=tests.u.Plugin.EchoExecutor())
        payload = tests.m.Plugin.Entity(name="executed-plugin")
        tests.tm.ok(api.register_plugin(payload))
        tests.tm.that(api.list_executions(), eq=[])
        tests.tm.that(api.list_running_executions(), eq=[])
        result = api.execute_plugin(payload.name, {"x": 1}, execution_id="caller-run")
        execution = tests.tm.ok(result)
        tests.tm.that(execution.execution_id, eq="caller-run")
        tests.tm.that(execution.input_data, eq={"x": 1})
        tests.tm.fail(execution.is_running)
        tests.tm.ok(execution.is_completed)
        tests.tm.ok(execution.success)
        tests.tm.not_none(execution.started_at)
        tests.tm.not_none(execution.completed_at)
        tests.tm.that(execution.error_message is None, truth=True)
        output = tests.tm.not_none(execution.result)
        tests.tm.that(output["plugin"], eq=payload.name)
        tests.tm.that(output["echo"], eq=execution.input_data)
        tests.tm.that(
            api.fetch_execution(execution.execution_id) is execution, truth=True
        )
        tests.tm.that(api.list_executions()[0] is execution, truth=True)
        tests.tm.that(api.list_running_executions(), eq=[])
        tests.tm.that(api.fetch_execution("absent-execution") is None, truth=True)
        tests.tm.that(api.cleanup_executions(), eq=1)
        tests.tm.that(api.list_executions(), eq=[])
        tests.tm.that(api.cleanup_executions(), eq=0)

    @staticmethod
    def test_execution_without_explicit_id_uses_owned_generator() -> None:
        """The execution operation uses the canonical model's identifier factory."""
        api = tests.FlextPluginApi(executor=tests.u.Plugin.EchoExecutor())
        payload = tests.m.Plugin.Entity(name="generated-run-plugin")
        tests.tm.ok(api.register_plugin(payload))
        first = tests.tm.ok(api.execute_plugin(payload.name, {}))
        second = tests.tm.ok(api.execute_plugin(payload.name, {}))
        tests.tm.that(first.execution_id, truth=True)
        tests.tm.that(first.execution_id != second.execution_id, truth=True)
        tests.tm.that(len(api.list_executions()), eq=2)
        tests.tm.that(api.cleanup_executions(), eq=2)

    @staticmethod
    def test_failed_executor_run_is_recorded_without_false_success() -> None:
        """Failure and the tracked execution expose the same error."""
        api = tests.FlextPluginApi(executor=tests.u.Plugin.FailingExecutor())
        payload = tests.m.Plugin.Entity(name="failed-run-plugin")
        tests.tm.ok(api.register_plugin(payload))
        result = api.execute_plugin(payload.name, {}, execution_id="failed-run")
        tests.tm.fail(result)
        execution = tests.tm.not_none(api.fetch_execution("failed-run"))
        tests.tm.ok(execution.is_completed)
        tests.tm.fail(execution.is_running)
        tests.tm.fail(execution.success)
        tests.tm.that(execution.error_message, eq=result.error)
        tests.tm.that(execution.result is None, truth=True)
        tests.tm.not_none(execution.started_at)
        tests.tm.not_none(execution.completed_at)
        tests.tm.that(api.list_running_executions(), eq=[])
        tests.tm.that(api.cleanup_executions(), eq=1)

    @staticmethod
    def test_unknown_plugin_and_absent_executor_do_not_create_executions() -> None:
        """Prerequisite failures cannot manufacture a completed execution."""
        api = tests.FlextPluginApi()
        tests.tm.fail(api.execute_plugin("missing-plugin", {}))
        payload = tests.m.Plugin.Entity(name="no-executor-plugin")
        tests.tm.ok(api.register_plugin(payload))
        tests.tm.fail(api.execute_plugin(payload.name, {}))
        tests.tm.that(api.list_executions(), eq=[])

    @staticmethod
    def test_status_and_transport_snapshot_observe_real_state() -> None:
        """Snapshot serialization preserves metadata without replacing payloads."""
        api = tests.FlextPluginApi(executor=tests.u.Plugin.EchoExecutor())
        active = tests.m.Plugin.Entity(
            name="active-plugin", is_enabled=True, author="Caller"
        )
        inactive = tests.m.Plugin.Entity(
            name="inactive-plugin", is_enabled=False, metadata={"source": "caller"}
        )
        tests.tm.ok(api.register_plugin(active))
        tests.tm.ok(api.register_plugin(inactive))
        tests.tm.ok(api.execute_plugin(active.name, {}))
        status = api.platform_status
        tests.tm.that(status["total_plugins"], eq=len(api.list_plugins().value))
        tests.tm.that(
            status["active_plugins"],
            eq=sum(payload.is_enabled for payload in api.list_plugins().value),
        )
        tests.tm.that(status["total_executions"], eq=len(api.list_executions()))
        tests.tm.that(
            status["running_executions"], eq=len(api.list_running_executions())
        )
        snapshot = tests.tm.ok(api.execute())
        tests.tm.that(snapshot.version, eq=c.Plugin.DEFAULT_PLUGIN_VERSION)
        serialized = tests.u.json_mapping_adapter().validate_python(
            snapshot.plugins[active.name]
        )
        tests.tm.that(serialized["author"], eq=active.author)
        serialized_inactive = tests.u.json_mapping_adapter().validate_python(
            snapshot.plugins[inactive.name]
        )
        tests.tm.that(serialized_inactive["metadata"], eq=inactive.metadata)
        tests.tm.that(api.fetch_plugin(active.name).value is active, truth=True)
        tests.tm.that(api.fetch_plugin(inactive.name).value is inactive, truth=True)

    @staticmethod
    def test_missing_discovery_and_loader_are_failed_prerequisites(
        tmp_path: Path,
    ) -> None:
        """Optional adapters do not cause hidden construction on first access."""
        api = tests.FlextPluginApi()
        tests.tm.fail(api.discover_plugins([str(tmp_path)]))
        tests.tm.fail(api.load_plugin(str(tmp_path / "missing.py")))
        tests.tm.that(api.list_plugins().value, eq=[])

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "start", [True, False], ids=["start", "stop"]
    )
    def test_hot_reload_reports_unavailable_without_changing_state(
        tmp_path: Path,
        *,
        start: bool,
    ) -> None:
        """An unavailable watcher fails explicitly and preserves owned state."""
        api = tests.FlextPluginApi()
        payload = tests.m.Plugin.Entity(name="hot-reload-plugin")
        tests.tm.ok(api.register_plugin(payload))
        before = payload.model_dump()

        result = (
            api.start_hot_reload([str(tmp_path)]) if start else api.stop_hot_reload()
        )

        tests.tm.that(tests.tm.fail(result), has="Hot reload is not implemented")
        tests.tm.that(api.list_plugins().value, eq=[payload])
        tests.tm.that(api.fetch_plugin(payload.name).value is payload, truth=True)
        tests.tm.that(payload.model_dump(), eq=before)
        tests.tm.that(api.list_executions(), eq=[])
