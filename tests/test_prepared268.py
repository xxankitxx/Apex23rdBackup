"""Exercise Windows image selection and shutdown on generated files, without starting Node."""
from contextlib import ExitStack
import hashlib
import json
import os
from pathlib import Path
import subprocess
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from apex import evidence_recorder as recorder, observer_prepare as prepare
from apex.evidence_recorder import Recorder


pytestmark = pytest.mark.skipif(os.name != "nt", reason="Windows observer image file sharing")


@pytest.fixture
def cache(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.delenv("NODE_DISABLE_COMPILE_CACHE", raising=False)
    monkeypatch.setattr(recorder.config, "DATA_DIR", str(tmp_path))
    monkeypatch.setattr(recorder.config, "STATIC_DIR", str(tmp_path))
    script, node = tmp_path / "worker.cjs", str(tmp_path / "node.exe")
    script.touch()
    Path(node).write_bytes(b"x")
    monkeypatch.setattr(Recorder, "SCRIPT", script)
    monkeypatch.setattr(Recorder, "_single_cpu_node", None)
    mask = Mock(return_value=15)
    monkeypatch.setattr(prepare, "_wide_windows_host", mask)
    command = Recorder.command(node)
    env = dict(APEX_GATEWAY_BUILD_ID="01234567", APEX_SR_PAPER="{}")
    folder = prepare.location(script, node, env)
    (folder / "bytecode" / "version").mkdir(parents=True)
    (folder / "ready").touch()
    identity = prepare._identity(node)
    (folder / "node-check.json").write_text(json.dumps([identity, "v24.1.0"]), encoding="ascii")
    image, metadata = folder / "builtins.blob", folder / "image.json"
    image.write_bytes(b"generated")
    digest = hashlib.sha256(image.read_bytes()).hexdigest()
    metadata.write_text(json.dumps([identity, prepare._IMAGE_FLAGS, digest]), encoding="ascii")
    inputs = (script, command, env)
    return SimpleNamespace(inputs=inputs, ordinary=prepare.apply(*inputs), image=image, metadata=metadata, mask=mask)


def test_missing_hold_recovery_and_single_cpu_never_select_image(cache, monkeypatch):
    pin = Mock(side_effect=AssertionError("ineligible launch attempted to pin"))
    monkeypatch.setattr(prepare, "_pin", pin)
    assert prepare.launch(*cache.inputs) == cache.ordinary
    script, command, env = cache.inputs
    single = [command[0], "--single-threaded", *command[1:]]
    with ExitStack() as hold:
        assert prepare.launch(*cache.inputs, first=False, hold=hold) == cache.ordinary
        assert prepare.launch(script, single, env, hold=hold) == (single, env)
    pin.assert_not_called()


def test_failed_pin_skips_image_and_preserves_bytecode(cache, monkeypatch):
    pin = Mock(side_effect=PermissionError())
    monkeypatch.setattr(prepare, "_pin", pin)
    with ExitStack() as hold:
        assert prepare.launch(*cache.inputs, hold=hold) == cache.ordinary
    pin.assert_called_once_with(cache.image)
    assert "NODE_COMPILE_CACHE" in cache.ordinary[1]


@pytest.mark.parametrize("mask", [None, 0xf0])
def test_launch_rechecks_cpu_allowance_after_successful_startup_probe(cache, mask):
    script, command, env = cache.inputs
    assert prepare.prepared_version(script, command[0], env, Recorder.MIN_NODE) == "v24.1.0"
    cache.mask.return_value = mask
    with ExitStack() as hold:
        assert prepare.launch(*cache.inputs, hold=hold) == cache.ordinary


def test_bad_image_metadata_rejected_before_pin(cache, monkeypatch):
    pin = Mock(side_effect=AssertionError("invalid metadata reached pin"))
    monkeypatch.setattr(prepare, "_pin", pin)
    data = cache.metadata.read_bytes()
    identity, flags, digest = json.loads(data)
    assert identity[3] == 1
    malformed = [b"[", b"\xff", b"null", data.ljust(2049), json.dumps([identity, flags[:-1], digest]).encode()]
    for size in (True, 1.0):
        identity[3] = size
        malformed.append(json.dumps([identity, flags, digest]).encode())
    for bad in malformed:
        cache.metadata.write_bytes(bad)
        with ExitStack() as hold:
            assert prepare.launch(*cache.inputs, hold=hold) == cache.ordinary
    pin.assert_not_called()


@pytest.mark.parametrize("scenario", ["normal", "stop", "error", "timeout", "unconfirmed"])
def test_shutdown_keeps_image_pinned_until_child_exits(cache, monkeypatch, scenario):
    _, command, env = cache.inputs
    monkeypatch.setattr(recorder.shutil, "which", lambda name: command[0])
    monkeypatch.setattr(Recorder, "observer_env", staticmethod(lambda tag: env.copy()))
    monkeypatch.setattr(Recorder, "_windows_pipe", staticmethod(lambda: None))
    monkeypatch.setattr(recorder, "StateBlob", Mock())
    monkeypatch.setattr(subprocess, "check_output", Mock(side_effect=AssertionError("unexpected probe")))
    rec, proc = Recorder(Mock()), Mock()
    proc.poll.return_value = None
    checks = []

    def observe(stage):
        try:
            with cache.image.open("r+b"):
                checks.append((stage, "writable"))
        except PermissionError:
            checks.append((stage, "pinned"))

    def spawn(args, **kwargs):
        proc.args = args
        observe("spawn")
        return proc

    def poll(*args):
        if scenario == "normal":
            proc.poll.return_value = 0
            return
        rec.done.set()
        if scenario == "error":
            raise RuntimeError("generated polling failure")

    def wait(timeout):
        observe("wait")
        if scenario == "unconfirmed" or (scenario == "timeout" and not proc.terminate.called):
            raise subprocess.TimeoutExpired(command, timeout)
        proc.poll.return_value = 0
        return 0

    monkeypatch.setattr(subprocess, "Popen", spawn)
    proc.stdin.close.side_effect = lambda: observe("close")
    proc.wait.side_effect = wait
    rec._poll_while_running = poll
    rec.done.wait = Mock(side_effect=lambda delay: rec.done.set())
    rec.run()
    retained = getattr(rec, "_unconfirmed_hold", None)
    try:
        assert "--snapshot-blob=" + str(cache.image) in proc.args
        waits = {"timeout": 2, "unconfirmed": 3}.get(scenario, 1)
        stages = ["spawn", "close"] + ["wait"] * waits
        assert checks == [(stage, "pinned") for stage in stages]
        assert rec.done.wait.call_count == int(scenario == "normal")
        if scenario == "unconfirmed":
            assert rec.worker is proc and rec.done.is_set()
            proc.kill.assert_called_once()
            with pytest.raises(PermissionError), cache.image.open("r+b"):
                pytest.fail("released before exit confirmation")
            proc.poll.return_value = 1
            rec.stop()
        with cache.image.open("r+b"):
            pass
    finally:
        if retained is not None:
            retained.close()
