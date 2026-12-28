"""28 Dec 2026: the mends made after the audit of ChatGPT's changes of 26-28 Dec (docs/198-213; record in docs/214).

Two things ChatGPT switched on by itself for the live session are now OFF unless the owner asks for them, each by one
environment value: the 24-book comparison (APEX_SHADOW24=1) and the thread boost (APEX_THREAD_BOOST=1).  The page of
the comparison says so in plain words, the launcher prints the Python that runs this system, the heavy-jobs warning
leaves out the system's own comparison worker, and the hand-off to the comparison is inside the engine's own time
account (loop_ms), so its cost shows wherever the engine's speed is shown."""
import os
import pathlib
import types

import pytest

import run_apex
from apex import host_perf

ROOT = pathlib.Path(__file__).resolve().parents[1]


def _dispatch(monkeypatch, value):
    said = []
    monkeypatch.setenv("APEX_LAUNCH_MODE", "live")
    if value is None:
        monkeypatch.delenv("APEX_THREAD_BOOST", raising=False)
    else:
        monkeypatch.setenv("APEX_THREAD_BOOST", value)
    inside = []
    with host_perf.live_dispatch("engine", said.append):
        inside.append(_thread_level())
    return said, inside[0], _thread_level()


def _thread_level():
    import ctypes
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.GetCurrentThread.restype = ctypes.c_void_p
    return k.GetThreadPriority(ctypes.c_void_p(k.GetCurrentThread()))


@pytest.mark.skipif(os.name != "nt", reason="Windows thread levels")
@pytest.mark.parametrize("value", [None, "", "0", "yes", "true"])
def test_the_thread_boost_is_off_unless_the_owner_asks_for_it(monkeypatch, value):
    said, inside, after = _dispatch(monkeypatch, value)
    assert said == ["engine scheduling unchanged, thread boost is off"]      # one plain line, not a warning
    assert inside == 0 and after == 0


@pytest.mark.skipif(os.name != "nt", reason="Windows thread levels")
@pytest.mark.parametrize("value", ["1", "1 ", " 1"])        # cmd's  set X=1 && ...  keeps the space before &&
def test_the_thread_boost_can_be_asked_for_and_always_hands_the_thread_back(monkeypatch, value):
    said, inside, after = _dispatch(monkeypatch, value)
    assert len(said) == 1 and "thread boost is off" not in said[0]
    assert inside in (0, 2) and after == 0                   # 2 only when the process class was raised by the launcher
    assert ("verified base 12" in said[0]) == (inside == 2)


def test_outside_a_live_session_the_thread_helper_does_nothing(monkeypatch):
    said = []
    monkeypatch.setenv("APEX_LAUNCH_MODE", "replay")
    monkeypatch.setenv("APEX_THREAD_BOOST", "1")
    with host_perf.live_dispatch("engine", said.append):
        pass
    assert said == []


def test_the_comparison_page_says_plainly_when_it_is_switched_off(monkeypatch):
    from apex import gateway
    for value in (None, "", "0", "yes"):
        if value is None:
            monkeypatch.delenv("APEX_SHADOW24", raising=False)
        else:
            monkeypatch.setenv("APEX_SHADOW24", value)
        page = gateway.live_shadow_comparison().body.decode("utf-8")
        assert "switched off for this session" in page and "unavailable" in page, value
        assert "http-equiv" not in page, value                 # nothing will come: the page does not reload for ever
        assert "engine log" not in page and "SHADOW 24" not in page, value      # no developer words on a page
    for value in ("1", "1 "):
        monkeypatch.setenv("APEX_SHADOW24", value)
        page = gateway.live_shadow_comparison().body.decode("utf-8")
        assert "No report for this session yet." in page and 'http-equiv="refresh" content="10"' in page, value
        assert "switched off" not in page and "engine log" not in page, value


def test_the_heavy_jobs_warning_leaves_out_the_systems_own_comparison_worker():
    out = ("1234|py -3.13 -m apex.replay_batch tapes\n"
           "55|C:\\Python313\\python.exe -B -m research.audits.doc210.live_worker psm_1 77 D:\\ApexOptions\\data 8780\n"
           "77|C:\\Python313\\python.exe run_apex.py live\n")

    def ok(cmd, **k):
        return types.SimpleNamespace(returncode=0, stdout=out)
    assert run_apex.busy_python(run=ok) == [(1234, "py -3.13 -m apex.replay_batch tapes")]


def test_the_hand_off_is_inside_the_engines_time_account_and_off_unless_asked():
    src = (ROOT / "apex/engine_main.py").read_text(encoding="utf-8")
    loop = src[src.index("    def _run_loop(self):"):src.index("\ndef main():")]
    sent = loop.index("comparison.after_step(self, ok, t0)")
    timed = loop.index("self.loop_ms = (time.perf_counter() - t0) * 1000")
    assert sent < timed < loop.index("self._loop_stat(self.loop_ms)")
    main = src[src.index("\ndef main():"):]
    assert 'os.environ.get("APEX_SHADOW24", "").strip() == "1"' in main
    assert 'os.environ.get("APEX_SHADOW24", "1")' not in src          # never on by default again without the owner's word
    assert 'os.environ.get("APEX_SHADOW24", "").strip() == "1"' in (ROOT / "apex/gateway.py").read_text(encoding="utf-8")
    launcher = (ROOT / "run_apex.py").read_text(encoding="utf-8")
    assert 'os.environ.get("APEX_SHADOW24", "").strip() == "1"' in launcher
    assert 'os.environ.get("APEX_SHADOW24", "1")' not in launcher


def test_owner_requested_live_comparison_and_thread_boost(monkeypatch):
    import run_apex
    names = ("APEX_SHADOW24", "APEX_THREAD_BOOST")
    for name in names:
        monkeypatch.delenv(name, raising=False)
    live = run_apex.child_env("live")
    assert all(live[name] == "1" for name in names)
    assert not any(name in run_apex.child_env("sim") for name in names)
    for name in names:
        monkeypatch.setenv(name, "0")
    assert all(run_apex.child_env("live")[name] == "0" for name in names)


def test_the_launcher_prints_the_python_that_runs_this_system():
    src = (ROOT / "run_apex.py").read_text(encoding="utf-8")
    body = src[src.index('"""', 3) + 3:]                       # the code, after the usage text at the top
    assert "python run_apex.py" not in body                    # on this laptop plain "python" is a build without numpy
    for text in ("run py -3.13 run_apex.py preflight", "then py -3.13 run_apex.py live",
                 "run py -3.13 run_apex.py session", "start with:  py -3.13 run_apex.py live"):
        assert text in body, text
