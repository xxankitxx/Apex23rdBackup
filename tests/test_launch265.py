"""Observer cache selection only, using temporary directories and no child process."""
from unittest.mock import Mock, patch

import pytest

from apex import observer_prepare


@pytest.fixture
def selection(tmp_path, monkeypatch):
    script = tmp_path / "session_evidence.cjs"
    command = ["node", "--max-old-space-size=96", "--max-semi-space-size=16", str(script)]
    env = {"APEX_OBSERVER_NS": "test"}
    monkeypatch.setattr(observer_prepare, "location", lambda *_: tmp_path)
    return script, command, env


def test_cache_selection_rechecks_marker_and_version_dir(tmp_path, selection):
    _, command, env = selection
    ready, data = tmp_path / "ready", tmp_path / "bytecode"

    def original():
        actual, child = observer_prepare.apply(*selection)
        assert actual is command and child is env

    ready.touch()
    original()  # missing
    data.touch()
    original()  # regular file
    data.unlink()
    data.mkdir()
    original()  # empty
    (data / "other").touch()
    original()  # no version directory
    version = data / "v-test"
    version.mkdir()
    prepared = (["node", "--no-lazy", *command[1:]], dict(env, NODE_COMPILE_CACHE=str(data)))
    assert observer_prepare.apply(*selection) == prepared
    ready.unlink()
    original()
    ready.touch()
    assert observer_prepare.apply(*selection) == prepared
    version.rmdir()
    original()
    assert "--no-lazy" not in command and "NODE_COMPILE_CACHE" not in env


@pytest.mark.parametrize("fail", [False, True])
def test_one_scan_releases_handle_on_match_or_error(tmp_path, selection, fail):
    (tmp_path / "ready").touch()
    _, command, env = selection
    entry = Mock()
    if fail:
        entry.is_dir.side_effect = PermissionError()
    else:
        entry.is_dir.return_value = True

    def listing():
        yield entry
        pytest.fail("scanned past the first match or error")

    with patch.object(observer_prepare.os, "scandir") as scan:
        handle = scan.return_value
        handle.__enter__.return_value = listing()
        actual, child = observer_prepare.apply(*selection)
        scan.assert_called_once_with(tmp_path / "bytecode")
        handle.__exit__.assert_called_once()
    if fail:
        assert actual is command and child is env
    else:
        assert actual[1] == "--no-lazy" and child["NODE_COMPILE_CACHE"] == str(tmp_path / "bytecode")
