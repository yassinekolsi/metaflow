from types import SimpleNamespace

import metaflow.runtime as runtime


class _DummyTask:
    def __init__(self):
        self.entrypoint = ["python", "flow.py"]
        self.step = "start"
        self.flow = SimpleNamespace(
            start=SimpleNamespace(wrappers=[], config_decorators=[]),
            _flow_state={runtime.FlowStateItems.CONFIGS: {}},
        )
        self.metadata_type = "local"
        self.environment_type = "local"
        self.datastore_type = "local"
        self.event_logger_type = "nullSidecarLogger"
        self.monitor_type = "nullSidecarMonitor"
        self.datastore_sysroot = "."
        self.decos = []
        self.run_id = "1"
        self.task_id = "2"
        self.input_paths = []
        self.split_index = None
        self.retries = 0
        self.user_code_retries = 0
        self.tags = []
        self.ubf_context = None


def test_cli_args_omit_namespace_option_when_global_namespace_is_none(monkeypatch):
    task = _DummyTask()

    monkeypatch.setattr(runtime, "flow_decorators", lambda _flow: [])
    monkeypatch.setattr(runtime, "get_namespace", lambda: None)

    cli_args = runtime.CLIArgs(task)
    args = cli_args.get_args()

    assert "--namespace" not in args


def test_spin_cli_args_omit_namespace_option_when_global_namespace_is_none(
    monkeypatch,
):
    task = _DummyTask()

    monkeypatch.setattr(runtime, "flow_decorators", lambda _flow: [])
    monkeypatch.setattr(runtime, "get_namespace", lambda: None)

    cli_args = runtime.CLIArgs(task, spin_pathspec="Flow/1/start/2")
    args = cli_args.get_args()

    assert "--namespace" not in args
