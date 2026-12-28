"""13 Dec 2026: the helpers started and stopped by run_apex.py (apex/companions.py). Owner: "I want forecast and other
things to run automatically along with the code when I run it ... whenever it is 3.45 PM, I want them to automatically
wrap up and close automatically."

Every child process here is a harmless stand-in (python -c ...), started by this test and stopped by it. The clock is a
fake one, so no test waits for a real back-off or a real close time. Nothing touches the live data folder: the data
folder is pytest's tmp_path."""
import os
import subprocess
import sys
import time
import types
from datetime import date, datetime, timedelta

import pytest

import run_apex
from apex import companions as C
from apex import config

SLEEPER = "import time; time.sleep(60)"
QUITTER = "import sys; sys.exit(7)"
# stops cleanly when its stop file appears (as the Forecast Lab does), and never by itself
POLITE = "import os, sys, time\nwhile not os.path.exists(sys.argv[1]): time.sleep(0.05)\n"
CLOSE = datetime(2026, 12, 14, 15, 45, tzinfo=config.IST)


class Clock:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t

    def sleep(self, s):
        self.t += s


class Rig:
    """Companions over stand-in children, with a fake clock, a fake wall time and every said line kept."""

    def __init__(self, tmp_path, helpers, code, now=None, close_at=CLOSE, fail=()):
        self.dir = str(tmp_path)
        self.clock = Clock()
        self.wall = now or CLOSE - timedelta(hours=6)
        self.lines, self.spawned, self.code, self.fail = [], [], code, set(fail)
        self.comp = C.Companions(helpers, self.dir, self.spawn, say=self.lines.append, close_at=close_at,
                                 now=lambda: self.wall, clock=self.clock, sleep=self.clock.sleep)

    def spawn(self, h, extra):
        if h.key in self.fail:
            raise OSError(2, "No such file or directory")
        code = self.code[h.key] if isinstance(self.code, dict) else self.code
        args = [os.path.join(self.dir, h.stop_file)] if h.stop_file else []
        p = subprocess.Popen([sys.executable, "-c", code] + args)
        self.spawned.append((h.key, p, extra))
        return p

    def count(self, key):
        return sum(1 for k, _, _ in self.spawned if k == key)

    def close(self):
        for _, p, _ in self.spawned:
            if p.poll() is None:
                p.kill()
            p.wait(timeout=10)


def gone(p, secs=15.0):
    end = time.time() + secs
    while p.poll() is None and time.time() < end:
        time.sleep(0.02)
    return p.poll() is not None


def H(key, **kw):
    return C.Helper(key, key.title(), "stand.in", **kw)


@pytest.fixture
def rig(tmp_path):
    made = []

    def make(helpers, code=SLEEPER, **kw):
        r = Rig(tmp_path, helpers, code, **kw)
        made.append(r)
        return r
    yield make
    for r in made:
        r.close()


# ── the table matches the Forecast Lab it starts ─────────────────────────────────────────────────────────────────
def test_table_matches_the_forecast_lab():
    from apex.forecast_lab import live
    h = C.HELPERS[0]
    assert [x.key for x in C.HELPERS] == ["forecast"] and h.module == "apex.forecast_lab.live"
    assert C.LOCK_AT == live.LOCK_AT
    assert os.path.relpath(live.LOCKF, live.STATE_DIR) == os.path.relpath(h.lock_file, "forecast_lab")
    assert os.path.relpath(live.STOPF, live.STATE_DIR) == os.path.relpath(h.stop_file, "forecast_lab")
    assert os.path.basename(live.STATE_DIR) == "forecast_lab" and h.stops_itself


def test_close_time_is_the_session_clock(monkeypatch):
    from apex.forecast_lab import live
    assert C.close_time(config, date(2026, 12, 14)) == CLOSE
    assert C.close_time(config, date(2026, 12, 1)).strftime("%H:%M") == "15:40"      # the clock that day traded under
    assert C.close_time(config, date(2026, 12, 14)).strftime("%H:%M") == "%02d:%02d" % config.MARKET_CLOSE
    h = C.HELPERS[0]
    assert C.helper_env(h, CLOSE, env={}) == {"APEX_LAB_STOP_AT": "15:45"}
    assert C.helper_env(h, None, env={}) == {"APEX_LAB_STOP_AT": "none"}             # a replay has no close time
    assert C.helper_env(h, CLOSE, env={"APEX_LAB_STOP_AT": "12:00"}) == {}           # the owner's own value stays
    monkeypatch.setenv("APEX_LAB_STOP_AT", "15:45")                                  # ... and the Lab reads it the same
    assert live.stop_at() == (15, 45) == live.STOP_AT
    monkeypatch.setenv("APEX_LAB_STOP_AT", "none")
    assert live.stop_at() is None


# ── start, and never twice ───────────────────────────────────────────────────────────────────────────────────────
def test_start_all_starts_each_helper_once(rig):
    r = rig([H("a"), H("b")])
    assert r.comp.start_all() == 2
    pids = r.comp.pids()
    assert len(pids) == 2 and r.comp.started() == ["A", "B"] and not r.comp.done
    assert r.comp.start_all() == 0 and r.comp.pids() == pids          # a second call starts nothing
    for _ in range(5):
        r.comp.tick()
    assert r.count("a") == 1 and r.count("b") == 1 and r.lines == []


def test_helper_already_running_by_hand_is_left_alone(rig, tmp_path):
    lockf = tmp_path / "x.lock"
    lockf.write_text('{"pid": 4242}', encoding="utf-8")
    fd = os.open(str(lockf), os.O_RDWR)                               # the lock a Lab started by hand holds
    try:
        os.lseek(fd, C.LOCK_AT, os.SEEK_SET)
        if sys.platform == "win32":
            import msvcrt
            msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        assert C.lock_held(str(lockf)) == (True, 4242)
        r = rig([H("a", lock_file="x.lock", stop_file="STOP")])
        assert r.comp.start_all() == 0 and r.spawned == []
        assert r.comp.state("a") == "external" and r.comp.done
        assert len(r.lines) == 1 and "already running (pid 4242)" in r.lines[0]
        r.wall = CLOSE + timedelta(seconds=1)                         # ... and nothing of ours is done to it at the close
        r.comp.tick()
        r.comp.stop_all()
        assert not (tmp_path / "STOP").exists() and len(r.lines) == 1
    finally:
        os.close(fd)
    assert C.lock_held(str(lockf)) == (False, None)                   # the probe left the file as it was
    assert lockf.read_text(encoding="utf-8") == '{"pid": 4242}'
    assert C.lock_held(str(tmp_path / "missing.lock")) == (False, None) and not (tmp_path / "missing.lock").exists()


# ── a helper that dies is restarted a few times, with back-off, then left off ────────────────────────────────────
def test_restart_with_backoff_then_left_off(rig):
    r = rig([H("a")], QUITTER)
    assert r.comp.start_all() == 1
    for n, wait in enumerate(C.BACKOFF_S, start=1):
        assert gone(r.spawned[-1][1])
        r.comp.tick()
        assert r.comp.state("a") == "waiting"
        assert f"exited (code 7) — restart {n} of {C.MAX_RESTARTS} in {wait:.0f} s" in r.lines[-1]
        r.clock.t += wait - 1
        r.comp.tick()
        assert r.count("a") == n                                      # not before the back-off has passed
        r.clock.t += 1
        r.comp.tick()
        assert r.count("a") == n + 1 and "started again" in r.lines[-1]
    assert gone(r.spawned[-1][1])
    r.comp.tick()
    assert r.comp.state("a") == "off" and "left off" in r.lines[-1] and r.comp.done
    r.clock.t += 3600
    for _ in range(3):
        r.comp.tick()
    assert r.count("a") == 1 + C.MAX_RESTARTS                         # never again that day


def test_helper_that_fails_to_start_warns_once_and_blocks_nothing(rig):
    r = rig([H("a"), H("b")], fail={"a"})
    t0 = time.time()
    assert r.comp.start_all() == 1                                    # b still starts
    assert time.time() - t0 < 5.0
    assert len(r.lines) == 1 and r.lines[0].startswith("WARNING: A could not be started (FileNotFoundError")
    r.clock.t += 3600
    for _ in range(3):
        r.comp.tick()
    assert len(r.lines) == 1 and r.count("b") == 1 and r.comp.state("a") == "off"


def test_a_fault_inside_never_reaches_the_supervisor(rig):
    r = rig([H("a")])
    r.comp.start_all()
    real = r.comp.sts[0].proc
    r.comp.sts[0].proc = types.SimpleNamespace(poll=lambda: 1 / 0, pid=1)
    r.comp.tick()
    r.comp.tick()                                                     # said once, raised never
    assert [x for x in r.lines if "internal fault" in x] == [r.lines[0]] and len(r.lines) == 1
    r.comp.sts[0].proc = real


# ── the close: by itself first, then its stop file, then terminated ──────────────────────────────────────────────
def test_close_time_graceful_then_forced(rig, tmp_path):
    polite = H("polite", stop_file="STOP_P", stops_itself=True)
    stubborn = H("stubborn", stop_file="STOP_S", stops_itself=True)
    r = rig([polite, stubborn], {"polite": POLITE, "stubborn": SLEEPER})
    assert r.comp.start_all() == 2
    p_polite, p_stub = r.spawned[0][1], r.spawned[1][1]
    r.wall = CLOSE - timedelta(seconds=1)
    r.comp.tick()
    assert r.lines == [] and not r.comp.stopping                      # a second before the close: nothing
    r.wall = CLOSE
    r.comp.tick()
    assert r.comp.stopping and r.lines[-1].startswith("15:45 close: asking the helpers to finish")
    assert not (tmp_path / "STOP_P").exists()                         # first it gets time to stop by itself
    r.clock.t += C.SELF_STOP_S - 1
    r.comp.tick()
    assert not (tmp_path / "STOP_P").exists() and p_polite.poll() is None
    r.clock.t += 1
    r.comp.tick()
    assert (tmp_path / "STOP_P").exists() and (tmp_path / "STOP_S").exists()      # now it is asked
    assert gone(p_polite) and p_polite.returncode == 0                # the polite one saved and left by itself
    r.comp.tick()
    assert r.comp.state("polite") == "done" and "Polite stopped (exit code 0)" in r.lines
    assert not (tmp_path / "STOP_P").exists()                         # our own request is not left behind
    assert p_stub.poll() is None and r.comp.state("stubborn") == "stopping"
    r.clock.t += C.GRACEFUL_S - 1
    r.comp.tick()
    assert p_stub.poll() is None                                      # not terminated before the time is up
    r.clock.t += 1
    r.comp.tick()
    assert f"terminating pid {p_stub.pid} (started by this launcher)" in r.lines[-1]
    assert gone(p_stub)
    r.comp.tick()
    assert r.comp.done and not (tmp_path / "STOP_S").exists()
    n = len(r.spawned)
    r.clock.t += 3600
    r.comp.tick()
    assert len(r.spawned) == n                                        # nothing is restarted after the close


def test_helper_that_stops_itself_at_the_close_is_not_restarted(rig):
    r = rig([H("a", stop_file="STOP", stops_itself=True)], QUITTER)
    r.comp.start_all()
    assert gone(r.spawned[0][1])
    r.wall = CLOSE + timedelta(seconds=2)                             # it left at the close, before our next look
    r.comp.tick()
    r.comp.tick()
    assert r.comp.done and r.count("a") == 1 and not os.path.exists(os.path.join(r.dir, "STOP"))
    assert not any("restart" in x for x in r.lines)


def test_no_start_after_the_close(rig):
    r = rig([H("a")], now=CLOSE + timedelta(minutes=1))
    assert r.comp.start_all() == 0 and r.spawned == [] and r.comp.done
    assert r.lines == ["helpers not started: it is past the close (15:45)"]


# ── a launcher stop (Ctrl+C, the end of the run) ─────────────────────────────────────────────────────────────────
def test_stop_all_asks_at_once_then_forces_only_its_own(rig, tmp_path):
    other = subprocess.Popen([sys.executable, "-c", SLEEPER])         # somebody else's process: never touched
    try:
        r = rig([H("polite", stop_file="STOP_P", stops_itself=True), H("plain")], {"polite": POLITE, "plain": SLEEPER})
        r.comp.start_all()
        p_polite, p_plain = r.spawned[0][1], r.spawned[1][1]
        r.comp.request_stop()                                         # returns at once; no wait for "by itself" here
        assert (tmp_path / "STOP_P").exists()
        assert gone(p_plain)                                          # no stop file of its own: terminated, by pid
        assert gone(p_polite) and p_polite.returncode == 0
        r.comp.stop_all()
        assert r.comp.done and r.comp.pids() == set() and not (tmp_path / "STOP_P").exists()
        assert other.poll() is None
    finally:
        other.kill()
        other.wait(timeout=10)


def test_stop_all_times_out_and_terminates(rig, tmp_path):
    r = rig([H("stubborn", stop_file="STOP_S")], SLEEPER)
    r.comp.start_all()
    p = r.spawned[0][1]
    (tmp_path / "keep").write_text("x", encoding="utf-8")
    r.comp.stop_all(timeout_s=3.0)                                    # fake seconds: shorter than GRACEFUL_S
    assert p.poll() is not None and r.comp.done
    assert not (tmp_path / "STOP_S").exists() and (tmp_path / "keep").exists()


def test_an_existing_stop_file_is_not_ours_to_remove(rig, tmp_path):
    (tmp_path / "STOP_S").write_text("the owner's", encoding="utf-8")
    r = rig([H("stubborn", stop_file="STOP_S")], SLEEPER)
    r.comp.start_all()
    r.comp.stop_all(timeout_s=1.0)
    assert r.comp.done and (tmp_path / "STOP_S").read_text(encoding="utf-8") == "the owner's"


# ── the switches ─────────────────────────────────────────────────────────────────────────────────────────────────
def test_switches():
    assert C.wanted("live", None, {}) == (True, None)
    assert C.wanted("live", False, {}) == (False, "--no-helpers")
    assert C.wanted("live", None, {"APEX_HELPERS": "0"}) == (False, "APEX_HELPERS=0")
    assert C.wanted("live", True, {"APEX_HELPERS": "0"}) == (True, None)             # the flag wins
    assert C.wanted("live", False, {"APEX_HELPERS": "1"})[0] is False
    for mode in ("replay", "sim"):
        assert C.wanted(mode, None, {}) == (False, None)                             # only when asked
        assert C.wanted(mode, True, {}) == (True, None)
        assert C.wanted(mode, None, {"APEX_HELPERS": "1"}) == (True, None)
    assert C.auto_close_wanted("live", False, {}) is True
    assert C.auto_close_wanted("live", True, {}) is False
    assert C.auto_close_wanted("live", False, {"APEX_AUTO_CLOSE": "0"}) is False
    assert C.auto_close_wanted("replay", False, {}) is False and C.auto_close_wanted("sim", False, {}) is False


def test_launcher_close_rule():
    start = CLOSE - timedelta(hours=7)
    at = lambda s: CLOSE + timedelta(seconds=s)                       # noqa: E731
    f = C.launcher_close
    assert f(CLOSE - timedelta(minutes=30), CLOSE, start, 0.5, True) is None         # in the session: never
    assert f(at(0), CLOSE, start, 0.5, True) is None
    assert f(at(C.AUTO_CLOSE_AFTER_S - 1), CLOSE, start, 0.5, True) is None          # the engine is still closing the day
    assert f(at(C.AUTO_CLOSE_AFTER_S), CLOSE, start, 0.5, True) == "close"
    assert f(at(600), CLOSE, start, 95.0, True) == "wait"                            # heartbeat stands still: learning
    assert f(at(600), CLOSE, start, None, True) == "wait"                            # never beat
    assert f(at(600), CLOSE, start, 0.5, False) == "wait"                            # engine down / being restarted
    assert f(at(600), CLOSE, at(60), 0.5, True) is None                              # started after the close: stays up
    assert f(at(600), None, start, 0.5, True) is None                                # no close time: stays up


# ── the wiring in run_apex.py ────────────────────────────────────────────────────────────────────────────────────
class FakePopen:
    made = []

    def __init__(self, cmd, cwd=None, env=None, **kw):
        self.cmd, self.cwd, self.env, self.pid, self.returncode = cmd, cwd, env, 4000 + len(FakePopen.made), None
        FakePopen.made.append(self)

    def poll(self):
        return self.returncode

    def terminate(self):
        self.returncode = 1

    kill = terminate

    def wait(self, timeout=None):
        return self.returncode


@pytest.fixture
def fake_popen(monkeypatch):
    FakePopen.made = []
    monkeypatch.setattr(run_apex, "subprocess", types.SimpleNamespace(Popen=FakePopen))
    monkeypatch.delenv("APEX_HELPERS", raising=False)
    monkeypatch.delenv("APEX_AUTO_CLOSE", raising=False)
    monkeypatch.delenv("APEX_LAB_STOP_AT", raising=False)
    return FakePopen


def far_config(day_ok=True):
    """The real session clock on a day far ahead, so the wall clock of the test run is never past its close."""
    return types.SimpleNamespace(IST=config.IST, session_clock=config.session_clock, is_trading_day=lambda d: day_ok,
                                 now_ist=config.now_ist)


def test_live_starts_the_forecast_lab_as_its_own_process(fake_popen, tmp_path):
    lines = []
    morning = datetime(2099, 6, 1, 8, 5, tzinfo=config.IST)
    comp, auto = run_apex.start_helpers("live", str(tmp_path), lines.append, far_config(), now=morning)
    assert auto == datetime(2099, 6, 1, 15, 45, tzinfo=config.IST)
    assert len(fake_popen.made) == 1
    p = fake_popen.made[0]
    assert p.cmd == [sys.executable, "-m", "apex.forecast_lab.live"] and p.cwd == run_apex.ROOT
    assert p.env["APEX_DATA"] == str(tmp_path) and p.env["APEX_LAB_STOP_AT"] == "15:45"
    assert lines == [f"Forecast Lab started with the system (pid {p.pid}); it stops by itself at 15:45"]
    comp.stop_all(timeout_s=0.0)
    assert not (tmp_path / "forecast_lab" / "STOP").exists()


def test_switched_off_starts_nothing(fake_popen, tmp_path, monkeypatch):
    lines = []
    morning = datetime(2099, 6, 1, 8, 5, tzinfo=config.IST)
    comp, auto = run_apex.start_helpers("live", str(tmp_path), lines.append, far_config(), helpers=False, now=morning)
    assert comp is None and auto is not None and "--no-helpers" in lines[0]          # the window still closes itself
    comp, auto = run_apex.start_helpers("live", str(tmp_path), lines.append, far_config(), stay_open=True,
                                        helpers=False, now=morning)
    assert comp is None and auto is None
    monkeypatch.setenv("APEX_HELPERS", "0")
    assert run_apex.start_helpers("live", str(tmp_path), lines.append, far_config(), now=morning)[0] is None
    monkeypatch.delenv("APEX_HELPERS")
    for mode in ("replay", "sim"):                                                   # not asked: nothing, and no line
        n = len(lines)
        assert run_apex.start_helpers(mode, str(tmp_path), lines.append, far_config(), now=morning) == (None, None)
        assert len(lines) == n
    assert run_apex.start_helpers("live", str(tmp_path), lines.append, far_config(day_ok=False), now=morning) == (None, None)
    assert "not a trading day" in lines[-1]
    assert fake_popen.made == []


def test_replay_starts_helpers_only_when_asked_and_with_no_stop_time(fake_popen, tmp_path):
    lines = []
    comp, auto = run_apex.start_helpers("replay", str(tmp_path), lines.append, far_config(), helpers=True)
    assert auto is None and len(fake_popen.made) == 1 and fake_popen.made[0].env["APEX_LAB_STOP_AT"] == "none"
    comp.stop_all(timeout_s=0.0)


def test_started_after_the_close_never_closes_by_itself(fake_popen, tmp_path):
    lines = []
    evening = datetime(2099, 6, 1, 16, 10, tzinfo=config.IST)
    comp, auto = run_apex.start_helpers("live", str(tmp_path), lines.append, far_config(), now=evening)
    assert auto is None


def test_a_fault_in_start_helpers_is_one_line(fake_popen, tmp_path):
    lines = []
    bad = types.SimpleNamespace(now_ist=config.now_ist, is_trading_day=lambda d: 1 / 0)
    assert run_apex.start_helpers("live", str(tmp_path), lines.append, bad) == (None, None)
    assert len(lines) == 1 and "the trading system is not affected" in lines[0]


def test_flags_are_on_the_command_line():
    src = open(run_apex.__file__, encoding="utf-8").read()
    for flag in ("--no-helpers", "--helpers", "--stay-open"):
        assert f'"{flag}"' in src
