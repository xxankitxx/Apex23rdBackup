"""Private Windows observer launch and generated publications only."""
from contextlib import ExitStack
import json
from pathlib import Path
import subprocess
import sys
from unittest.mock import Mock

import pytest

from apex import config, evidence_recorder, observer_prepare
from apex.evidence_recorder import Recorder


@pytest.mark.skipif(sys.platform != "win32", reason="Windows file sharing and observer cache")
def test_image_pinned_through_spawn_and_released_after_eof(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "cache"))
    monkeypatch.delenv("NODE_DISABLE_COMPILE_CACHE", raising=False)
    monkeypatch.delenv("APEX_SR_PAPER_ON", raising=False)
    monkeypatch.setattr(config, "DATA_DIR", str(tmp_path))
    monkeypatch.setattr(config, "STATIC_DIR", str(tmp_path))
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "research/audits"))
    from observer_pipe235 import BASE, generated

    node, reason = Recorder.runtime()
    assert node, reason
    script, env, command = Recorder.SCRIPT, Recorder.observer_env("268"), Recorder.command(node)
    if not observer_prepare._identity(node) or "--single-threaded" in command:
        pytest.skip("No prepared runtime on restricted or single-CPU hosts")
    if subprocess.check_output([node, "-p", "typeof require('node:module').enableCompileCache"],
                               env=Recorder.child_env(), creationflags=subprocess.CREATE_NO_WINDOW).strip() != b"function":
        pytest.skip("Node has no compile cache")

    # A caller's preload must survive launch but never enter either builder.
    clock, ran = tmp_path / "clock.cjs", tmp_path / "preloaded"
    clock.write_text(f"require('node:fs').appendFileSync({json.dumps(str(ran))}, 'x');"
                     f"Date.now=()=>{(BASE + 1) * 1000};", encoding="ascii")
    cmd = [node, "-r", str(clock), *command[1:command.index(str(script)) + 1]]
    info = observer_prepare.prepare(script, cmd, env)
    assert not ran.exists()
    if not info["builtinBytes"]:
        pytest.skip("Node did not prepare a built-in image")
    image = observer_prepare.location(script, node, env) / "builtins.blob"
    moved = image.with_suffix(".moved")
    assert image.stat().st_size == info["builtinBytes"]

    def pinned():
        with pytest.raises(PermissionError):
            image.rename(moved)
        with pytest.raises(PermissionError):
            image.unlink()
        with pytest.raises(PermissionError), image.open("r+b"):
            pytest.fail("Image opened for writing while selected")

    # Intercept exactly the interval after validation and before Node opens it.
    spawn = subprocess.Popen
    selected = []

    def checked_spawn(args, **kwargs):
        selected.append("--snapshot-blob=" + str(image) in args)
        if selected[-1]:
            pinned()
        return spawn(args, **kwargs)

    monkeypatch.setattr(subprocess, "Popen", checked_spawn)
    inputs = [generated(150, i, 4) for i in range(5)]

    def capture(first):
        folder = tmp_path / ("first" if first else "recovery")
        folder.mkdir()
        rec = Recorder(lambda *_: None)
        with ExitStack() as hold:
            with Recorder._launch([*cmd, str(folder), str(folder)], env=env, cwd=folder, hold=hold,
                                  initial_worker=first, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                  creationflags=subprocess.CREATE_NO_WINDOW) as proc:
                assert selected[-1] == first
                for packet in inputs:
                    rec._send(proc, *packet)
                out, err = proc.communicate(timeout=15)
                assert proc.returncode == 0 and not out and b"8/8 verified" in err, err
            assert proc.stdin.closed and rec.sent == len(inputs) and rec._pending is None
            if first:
                pinned()
        with image.open("r+b"):
            pass
        files = {p.name: p.read_bytes() for p in folder.iterdir()}
        snap = json.loads(files["current.json"])
        assert snap["health"]["sequence"] == 10 and snap["srObserver"]["publications"] == 5
        assert all(snap["health"][k] == 0 for k in (
            "gaps", "skipped", "reordered", "ageRejected", "inputRejected", "failures", "snapshotFailures"))
        return files

    assert capture(True) == capture(False)
    assert selected == [True, False] and ran.read_bytes() == b"xx"
    # An existing writer or failed digest must not disable the ordinary
    # launcher, or pin a rejected image for the replacement's lifetime.
    ordinary = observer_prepare.apply(script, cmd, env)
    with ExitStack() as hold:
        with image.open("r+b") as writer:
            assert observer_prepare.launch(script, cmd, env, hold=hold) == ordinary
            writer.truncate(1)
        assert observer_prepare.launch(script, cmd, env, hold=hold) == ordinary
        image.rename(moved)
    moved.unlink()
    assert not Recorder.directory().exists()


@pytest.mark.skipif(sys.platform != "win32", reason="Windows worker recovery")
def test_early_image_exit_retries_once_without_image(tmp_path, monkeypatch):
    """Inject a missing blob at launch and check the real child's exit and retry."""
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "cache"))
    monkeypatch.setattr(config, "DATA_DIR", str(tmp_path))
    monkeypatch.setattr(config, "STATIC_DIR", str(tmp_path))
    readers = [Mock(), Mock()]
    monkeypatch.setattr(evidence_recorder, "StateBlob", Mock(side_effect=readers))
    node, reason = Recorder.runtime()
    assert node, reason
    rec = Recorder(Mock())
    rec._startup_runtime = Mock(return_value=(node, reason))
    rec.runtime = Mock(wraps=Recorder.runtime)
    selected, exits, delays = [], [], []

    def inject(script, command, env, *, first, hold):
        selected.append(first)
        if first:
            return [command[0], "--snapshot-blob=" + str(tmp_path / "missing.blob"), *command[1:]], env
        return command, env

    def observe(proc, reader, backup):
        if exits:
            proc.stdin.close()  # EOF for the ordinary replacement with no inputs.
        exits.append(proc.wait(timeout=10))

    def pause(delay):
        delays.append(delay)
        if len(delays) == 2:
            rec.done.set()

    monkeypatch.setattr(observer_prepare, "launch", inject)
    rec._poll_while_running = observe
    rec.done.wait = pause
    rec.run()
    assert selected == [True, False] and exits[0] != 0 and exits[1] == 0
    assert delays == [0, rec.RETRY_S] and rec.worker is None
    rec._startup_runtime.assert_called_once_with()
    rec.runtime.assert_called_once_with()
    for reader in readers:
        reader.read.assert_not_called()
        reader.close.assert_called_once_with()
    assert [p.name for p in rec.directory().iterdir()] == ["worker.log"]
