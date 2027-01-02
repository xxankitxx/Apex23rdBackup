"""Generated Windows startup checks. All files are temporary and no child is started."""
import ctypes
import json
import os
from pathlib import Path
import subprocess
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from apex import evidence_recorder as recorder, observer_prepare as prepare
from apex.evidence_recorder import Recorder


pytestmark = pytest.mark.skipif(os.name != "nt", reason="Windows observer preparation")


@pytest.fixture
def host(monkeypatch):
    state = SimpleNamespace(allowed=15, system=15, job=False, rate=0, failed=None)
    dll = Mock()
    dll.GetActiveProcessorGroupCount.return_value = 1

    def affinity(handle, allowed, system):
        allowed._obj.value, system._obj.value = state.allowed, state.system
        return state.failed != "affinity"

    def job(handle, parent, result):
        result._obj.value = state.job
        return state.failed != "job"

    def rate(handle, kind, result, size, used):
        assert kind == 15
        result._obj[0] = state.rate
        return state.failed != "rate"

    dll.GetProcessAffinityMask.side_effect = affinity
    dll.IsProcessInJob.side_effect = job
    dll.QueryInformationJobObject.side_effect = rate
    state.dll = dll
    monkeypatch.setattr(ctypes, "WinDLL", lambda *args, **kwargs: dll)
    return state


def test_only_one_unrestricted_multi_cpu_group_qualifies(host):
    assert prepare._wide_windows_host() == 15
    host.dll.GetActiveProcessorGroupCount.return_value = 2
    assert prepare._wide_windows_host() is None
    host.dll.GetActiveProcessorGroupCount.return_value = 1
    host.allowed = 3
    assert prepare._wide_windows_host() is None
    host.allowed = host.system = 1
    assert prepare._wide_windows_host() is None
    host.allowed = host.system = 3
    host.job = True
    assert prepare._wide_windows_host() == 3
    host.rate = 1
    assert prepare._wide_windows_host() is None
    host.rate = 0
    for failed in ("affinity", "job", "rate"):
        host.failed = failed
        assert prepare._wide_windows_host() is None


@pytest.fixture
def prepared(host, tmp_path, monkeypatch):
    node = str(tmp_path / "node.exe")
    script = tmp_path / "observer.cjs"
    Path(node).write_bytes(b"A")
    script.touch()
    env = dict(APEX_GATEWAY_BUILD_ID="01234567", APEX_SR_PAPER="{}")
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.delenv("NODE_DISABLE_COMPILE_CACHE", raising=False)
    monkeypatch.setattr(recorder.config, "DATA_DIR", str(tmp_path))
    monkeypatch.setattr(recorder.config, "STATIC_DIR", str(tmp_path))
    monkeypatch.setattr(Recorder, "SCRIPT", script)
    monkeypatch.setattr(Recorder, "_single_cpu_node", None)
    monkeypatch.setattr(Recorder, "observer_env", staticmethod(lambda tag: env.copy()))
    monkeypatch.setattr(recorder.shutil, "which", lambda name: node)
    check = Mock(return_value="v24.3.0 4\n")
    monkeypatch.setattr(subprocess, "check_output", check)
    folder = prepare.location(script, node, env)
    (folder / "bytecode" / "v-test").mkdir(parents=True)
    (folder / "ready").touch()
    assert prepare._save_probe(folder, node, env, prepare._identity(node))
    check.assert_called_once()
    check.reset_mock()
    check.return_value = "v22.1.0 1\n"
    return SimpleNamespace(node=node, env=env, check=check, folder=folder, record=folder / "node-check.json")


def test_exact_match_skips_startup_probe_only(prepared):
    node = prepared.node
    Recorder._single_cpu_node = node
    assert Recorder._startup_runtime() == (node, "Node.js v24.3.0")
    prepared.check.assert_not_called()
    assert "--single-threaded" not in Recorder.command(node)
    assert Recorder.runtime() == (node, "Node.js v22.1.0")
    prepared.check.assert_called_once()
    assert "--single-threaded" in Recorder.command(node)


def assert_fresh_probe(p):
    assert Recorder._startup_runtime() == (p.node, "Node.js v22.1.0")
    p.check.assert_called_once()
    assert "--single-threaded" in Recorder.command(p.node)


def test_replaced_exe_even_with_same_size_and_timestamp(prepared, tmp_path):
    original = os.stat(prepared.node)
    other = tmp_path / "other.exe"
    other.write_bytes(b"B")
    os.utime(other, ns=(original.st_atime_ns, original.st_mtime_ns))
    os.replace(other, prepared.node)
    assert prepare.location(Recorder.SCRIPT, prepared.node, prepared.env) == prepared.folder
    assert_fresh_probe(prepared)


def test_mask_changed_even_with_same_cpu_count(prepared, host):
    host.allowed = host.system = 0xf0
    assert_fresh_probe(prepared)


def test_single_processor_at_startup(prepared, host):
    host.allowed = host.system = 1
    assert_fresh_probe(prepared)


def test_changed_build(prepared):
    prepared.env["APEX_GATEWAY_BUILD_ID"] = "76543210"
    assert_fresh_probe(prepared)


def test_disabled_cache(prepared, monkeypatch):
    monkeypatch.setenv("NODE_DISABLE_COMPILE_CACHE", "1")
    assert_fresh_probe(prepared)


def test_unreadable_affinity(prepared, host):
    host.dll.GetProcessAffinityMask.side_effect = PermissionError()
    assert_fresh_probe(prepared)


def test_changed_mask_during_offline_probe(prepared, host):
    p = prepared
    p.record.unlink()
    original = prepare._identity(p.node)
    host.allowed = host.system = 0xf0
    p.check.return_value = "v24.3.0 4"
    assert not prepare._save_probe(p.folder, p.node, p.env, original)
    assert not p.record.exists()


def test_missing_script_remains_unavailable(prepared):
    Recorder.SCRIPT.unlink()
    assert Recorder._startup_runtime() == (None, "Session observer script missing")
    prepared.check.assert_not_called()


@pytest.mark.parametrize("name", ["ready", "bytecode", "node-check.json"])
def test_missing_prerequisite(prepared, name):
    (prepared.folder / name).rename(prepared.folder / "missing")
    assert_fresh_probe(prepared)


@pytest.mark.parametrize("version", [24, "v19.9.9", "v24", "v24.3.0-beta", "v24.3.\u0660"])
def test_unsupported_version(prepared, version):
    identity, _ = json.loads(prepared.record.read_bytes())
    prepared.record.write_bytes(json.dumps([identity, version]).encode())
    assert_fresh_probe(prepared)


@pytest.mark.parametrize("size", [True, 1.0, "1", None])
def test_identity_requires_integer_metadata(prepared, size):
    identity, version = json.loads(prepared.record.read_bytes())
    assert identity[3] == 1  # Both true and 1.0 compare equal to the real one-byte size.
    identity[3] = size
    prepared.record.write_bytes(json.dumps([identity, version]).encode())
    assert_fresh_probe(prepared)


@pytest.mark.parametrize("data", [b"[", b"\xff", b"null", b"[]"])
def test_corrupt_record(prepared, data):
    prepared.record.write_bytes(data)
    assert_fresh_probe(prepared)


def test_oversized_but_valid_json_record(prepared):
    prepared.record.write_bytes(prepared.record.read_bytes().ljust(2049))
    assert_fresh_probe(prepared)


@pytest.mark.parametrize("answer", [
    "v24.3.0 1", "v24.3.0 +4", "v24.3.0 \u0664", "v24.x.0 4", "v19.1.0 4",
    subprocess.TimeoutExpired("node", 15),
])
def test_failed_refresh_invalidates_old_success(prepared, monkeypatch, answer):
    p = prepared
    for i in range(16):
        (p.folder / "bytecode" / "v-test" / str(i)).write_bytes(b"x")
    result = Mock(stderr=b"input closed by the gateway after 0 publications")
    monkeypatch.setattr(subprocess, "run", Mock(return_value=result))
    p.check.side_effect = [answer]
    report = prepare.prepare(Recorder.SCRIPT, Recorder.command(p.node), p.env)
    assert report["verifiedRuntime"] is False
    p.check.assert_called_once()
    p.check.reset_mock(side_effect=True)
    assert_fresh_probe(p)


def test_recovery_rechecks_node_and_does_not_forward_initial_worker_to_popen(prepared, monkeypatch):
    r = Recorder(Mock())
    r._poll_while_running = Mock()
    r.done.wait = Mock(side_effect=lambda delay: r.done.set() if r.done.wait.call_count == 2 else None)
    monkeypatch.setattr(recorder, "StateBlob", Mock())
    monkeypatch.setattr(Recorder, "_windows_pipe", staticmethod(lambda: None))
    proc = Mock()
    proc.poll.return_value = 1
    popen = Mock(return_value=proc)
    monkeypatch.setattr(subprocess, "Popen", popen)
    closed = []

    def select(script, command, env, **kwargs):
        kwargs["hold"].callback(closed.append, kwargs["first"])
        return command, env

    launch = Mock(side_effect=select)
    monkeypatch.setattr(prepare, "launch", launch)
    r.run()
    assert [c.kwargs["first"] for c in launch.call_args_list] == [True, False]
    assert closed == [True, False]
    first, retry = popen.call_args_list
    for call in (first, retry):
        assert "initial_worker" not in call.kwargs and "hold" not in call.kwargs
    assert "--single-threaded" not in first.args[0] and "--single-threaded" in retry.args[0]
    prepared.check.assert_called_once()
