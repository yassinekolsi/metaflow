import asyncio
import signal

from metaflow.runner import subprocess_manager as spm


def test_kill_processes_uses_process_group(monkeypatch):
    calls = []

    monkeypatch.setattr(spm.os, "getpgid", lambda pid: pid)
    monkeypatch.setattr(spm.os, "getpgrp", lambda: -1)
    monkeypatch.setattr(spm.os, "killpg", lambda pgid, sig: calls.append((pgid, sig)))
    monkeypatch.setattr(spm.time, "sleep", lambda _: None)

    def fail_if_called(_):
        raise AssertionError("Shell fallback should not be called when killpg succeeds")

    monkeypatch.setattr(spm.subprocess, "check_call", fail_if_called)

    spm.kill_processes_and_descendants(["123"], termination_timeout=0)

    assert calls == [(123, signal.SIGTERM), (123, signal.SIGKILL)]


def test_kill_processes_falls_back_when_group_is_unsafe(monkeypatch):
    calls = []

    monkeypatch.setattr(spm.os, "getpgid", lambda pid: 999)
    monkeypatch.setattr(spm.os, "getpgrp", lambda: 999)
    monkeypatch.setattr(spm.time, "sleep", lambda _: None)
    monkeypatch.setattr(spm.subprocess, "check_call", lambda cmd: calls.append(cmd))

    spm.kill_processes_and_descendants(["123", "456"], termination_timeout=0)

    assert calls == [
        ["pkill", "-TERM", "-P", "123", "456"],
        ["kill", "-TERM", "123", "456"],
        ["pkill", "-KILL", "-P", "123", "456"],
        ["kill", "-KILL", "123", "456"],
    ]


def test_async_kill_processes_uses_process_group(monkeypatch):
    calls = []

    monkeypatch.setattr(spm.os, "getpgid", lambda pid: pid)
    monkeypatch.setattr(spm.os, "getpgrp", lambda: -1)
    monkeypatch.setattr(spm.os, "killpg", lambda pgid, sig: calls.append((pgid, sig)))

    async def no_sleep(_):
        return None

    async def fail_if_called(*_args, **_kwargs):
        raise AssertionError("Async shell fallback should not be called when killpg succeeds")

    monkeypatch.setattr(spm.asyncio, "sleep", no_sleep)
    monkeypatch.setattr(spm.asyncio, "create_subprocess_exec", fail_if_called)

    asyncio.run(spm.async_kill_processes_and_descendants(["321"], termination_timeout=0))

    assert calls == [(321, signal.SIGTERM), (321, signal.SIGKILL)]
