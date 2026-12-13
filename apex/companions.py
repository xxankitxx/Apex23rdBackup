"""13 Dec 2026 (owner: "I want forecast and other things to run automatically along with the code when I run it. I do
not want to start it as a separate process. Whenever it is 3.45 PM, I want them to automatically wrap up and close").

The helpers that used to be started by hand beside `run_apex.py live`. Each one stays a SEPARATE operating-system
process (a slow or crashed helper can never stall the engine); run_apex.py only starts it, watches it and stops it.

  - HELPERS is the table. Today it holds one row, the Forecast Lab (apex/forecast_lab/live.py).
  - Companions.start_all() starts every helper that is not already running (its OS lock is probed first, so a Lab
    started by hand is left alone and never doubled). A helper that cannot be started gives one warning line.
  - Companions.tick(), once a second from the supervisor loop: a helper that died is started again after 5, 20 and
    60 s, three times in all, then left off with a warning. At the session's close time (config.session_clock(day)
    ["close"], 15:45 now) every helper is asked to finish: first it gets SELF_STOP_S to stop by itself (the Lab does),
    then its own stop file is created, and only after GRACEFUL_S more is it terminated, by the pid this launcher
    started and no other.
  - Companions.request_stop() / stop_all() do the same at a Ctrl+C or when the launcher ends.
Nothing here reads a price, touches the shared table or the books, or runs inside the engine or the feed. No call
raises into the supervisor: a fault in this module is one printed line.

Switches: `run_apex.py live --no-helpers` or APEX_HELPERS=0 turns it off; sim and replay start no helper unless
`--helpers` or APEX_HELPERS=1. launcher_close() is the rule by which the live launcher ends by itself after the close
(`--stay-open` or APEX_AUTO_CLOSE=0 keeps it up)."""
import json
import os
import sys
import time
from dataclasses import dataclass
from datetime import datetime, time as dtime

LOCK_AT = 1 << 20          # the locked byte of a helper's lock file: apex/forecast_lab/live.py LOCK_AT (tested equal).
                           # Not imported from there: that import would load numpy and the whole Lab into the launcher.
MAX_RESTARTS = 3           # a helper that died mid-session is started again this many times in all ...
BACKOFF_S = (5.0, 20.0, 60.0)   # ... after these waits; then it is left off for the day
SELF_STOP_S = 20.0         # at the close a helper that stops by itself gets this long before it is asked
GRACEFUL_S = 30.0          # after it is asked (its stop file), this long before it is terminated
KILL_S = 5.0               # after terminate, this long before kill
STOP_ALL_S = 45.0          # stop_all(): the whole wait at a launcher stop; then whatever is left is terminated
AUTO_CLOSE_AFTER_S = 300.0 # the live launcher ends by itself this long after the close (the engine closes and learns
                           # the day by itself in the minute after the close; that took 34 s to 2 min on 7-11 Dec)
HB_FRESH_S = 10.0          # ... and only while the engine's heartbeat is this fresh (it stands still while it learns)
OFF = ("0", "off", "no", "false")
ON = ("1", "on", "yes", "true")


@dataclass(frozen=True)
class Helper:
    key: str
    title: str
    module: str                  # started as  <python> -m <module> <args>
    args: tuple = ()
    lock_file: str = ""          # under the data folder: OS-locked by the helper for as long as it runs
    stop_file: str = ""          # under the data folder: creating it asks the helper to save and exit
    stops_itself: bool = False   # it exits by itself at the close
    stop_env: str = ""           # the environment variable that tells it the stop time (HH:MM, or "none")


HELPERS = (
    Helper("forecast", "Forecast Lab", "apex.forecast_lab.live", lock_file=os.path.join("forecast_lab", "live.lock"),
           stop_file=os.path.join("forecast_lab", "STOP"), stops_itself=True, stop_env="APEX_LAB_STOP_AT"),
)


def wanted(mode, flag=None, env=None):
    """(start the helpers?, why not). flag: True for --helpers, False for --no-helpers, None when neither was given.
    The flag wins over APEX_HELPERS; with neither, only a live run starts them."""
    env = os.environ if env is None else env
    v = (env.get("APEX_HELPERS") or "").strip().lower()
    if flag is False:
        return False, "--no-helpers"
    if flag is True:
        return True, None
    if v in OFF:
        return False, f"APEX_HELPERS={v}"
    if v in ON:
        return True, None
    return (True, None) if mode == "live" else (False, None)


def auto_close_wanted(mode, stay_open=False, env=None):
    """Does the launcher end by itself after the close? Live only; --stay-open or APEX_AUTO_CLOSE=0 keeps it up."""
    env = os.environ if env is None else env
    return mode == "live" and not stay_open and (env.get("APEX_AUTO_CLOSE") or "").strip().lower() not in OFF


def close_time(config, day):
    """The derivatives close of that session day as an IST datetime, from the one session clock (apex/config.py)."""
    hh, mm = config.session_clock(day)["close"]
    return datetime.combine(day, dtime(hh, mm), tzinfo=config.IST)


def helper_env(helper, close_at, env=None):
    """Extra environment for one helper: its stop time from the session clock ("none" for a run with no close time,
    a replay or a sim). A value the owner already set is never replaced."""
    env = os.environ if env is None else env
    if not helper.stop_env or env.get(helper.stop_env):
        return {}
    return {helper.stop_env: close_at.strftime("%H:%M") if close_at is not None else "none"}


def lock_held(path):
    """(held, pid): is another process holding the OS lock on this file? A probe: the byte is taken and released at
    once (research/nightly_all.lock_held does the same). The file is never created or written. Never raises."""
    try:
        fd = os.open(path, os.O_RDWR)
    except OSError:
        return False, None
    held = False
    try:
        os.lseek(fd, LOCK_AT, os.SEEK_SET)
        if sys.platform == "win32":
            import msvcrt
            try:
                msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
            except OSError:
                held = True
            else:
                os.lseek(fd, LOCK_AT, os.SEEK_SET)
                msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError:
                held = True
            else:
                fcntl.flock(fd, fcntl.LOCK_UN)
    except OSError:
        pass
    finally:
        try:
            os.close(fd)
        except OSError:
            pass
    pid = None
    if held:
        try:
            with open(path, encoding="utf-8") as f:
                pid = (json.loads(f.read(4096) or "null") or {}).get("pid")
        except (OSError, ValueError, AttributeError):
            pid = None
    return held, pid


def launcher_close(now, close_at, started_at, hb_age_s, engine_alive, after_s=None, fresh_s=None):
    """None, "close" or "wait": may the live launcher end by itself now?
    None  : no close time (not a trading day, not live), or the launcher was started after the close (the owner is
            looking at the finished day: it stays up until Ctrl+C), or it is not yet after_s past the close.
    close : the engine is running and its heartbeat is fresh. The heartbeat advances only when a step has completed,
            and the step of the minute after the close closes and learns the day, so a fresh heartbeat this late means
            that work is done (the stop path closes the day itself if it somehow is not).
    wait  : the engine is down, has never beaten, or its heartbeat stands still (it may be learning): the launcher
            never stops a busy engine by itself."""
    if close_at is None or started_at is None or started_at >= close_at:
        return None
    if (now - close_at).total_seconds() < (AUTO_CLOSE_AFTER_S if after_s is None else after_s):
        return None
    fresh = HB_FRESH_S if fresh_s is None else fresh_s
    if engine_alive and hb_age_s is not None and 0 <= hb_age_s <= fresh:
        return "close"
    return "wait"


class _St:
    def __init__(self, helper):
        self.h = helper
        self.proc = None
        self.state = "off"       # off | running | waiting | stopping | external | done
        self.restarts = 0
        self.due = None          # clock() at which a waiting helper is started again
        self.phase = 0           # while stopping: 0 waiting for it, 1 asked, 2 terminated, 3 killed
        self.grace = 0.0
        self.mark = 0.0
        self.stop_made = False   # this launcher created the stop file (so only it removes a left-over one)


class Companions:
    """See the module text. spawn(helper, extra_env) returns a subprocess.Popen; now() an aware datetime; clock() the
    seconds used for every wait (both are faked in the tests)."""

    def __init__(self, helpers, data_dir, spawn, say=print, close_at=None, now=None, clock=time.monotonic,
                 sleep=time.sleep):
        self.data_dir = data_dir
        self.spawn = spawn
        self.say_fn = say
        self.close_at = close_at
        self.now = now or (lambda: datetime.now(close_at.tzinfo if close_at is not None else None))
        self.clock = clock
        self.sleep = sleep
        self.sts = [_St(h) for h in helpers]
        self.stopping = False
        self.stop_t0 = 0.0
        self._fault_said = False

    # ── small things ────────────────────────────────────────────────────────────────────────────────────────────
    def say(self, msg):
        try:
            self.say_fn(msg)
        except Exception:
            pass

    def _path(self, rel):
        return os.path.join(self.data_dir, rel)

    def _guard(self, fn, *a):
        """Nothing in here may raise into the supervisor loop: a fault is said once and the helpers are left alone."""
        try:
            return fn(*a)
        except Exception as e:
            if not self._fault_said:
                self._fault_said = True
                self.say(f"helpers: internal fault ({type(e).__name__}: {e}); the trading system is not affected")
            return None

    def pids(self):
        """The pids of the helper processes this launcher started and that are still running."""
        return {s.proc.pid for s in self.sts if s.proc is not None and s.proc.poll() is None}

    def started(self):
        return [s.h.title for s in self.sts if s.state == "running"]

    @property
    def done(self):
        """True when no helper of this launcher is running, waiting to be restarted or being stopped."""
        return not any(s.state in ("running", "waiting", "stopping") for s in self.sts)

    def state(self, key):
        return next(s.state for s in self.sts if s.h.key == key)

    # ── start ───────────────────────────────────────────────────────────────────────────────────────────────────
    def start_all(self):
        """Start every helper that is not already running. Returns the number started. Never raises, never waits."""
        return self._guard(self._start_all) or 0

    def _start_all(self):
        if self.close_at is not None and self.now() >= self.close_at:
            for s in self.sts:
                s.state = "done"
            if self.sts:
                self.say(f"helpers not started: it is past the close ({self.close_at.strftime('%H:%M')})")
            return 0
        return sum(1 for s in self.sts if self._start(s))

    def _start(self, s):
        h = s.h
        if s.proc is not None and s.proc.poll() is None:      # ours is alive: never a second one
            s.state = "running"
            return False
        if h.lock_file:
            held, pid = lock_held(self._path(h.lock_file))
            if held:
                s.state = "external"
                self.say(f"{h.title} is already running" + (f" (pid {pid})" if pid else "")
                         + ": not started a second time, and this launcher will not stop it")
                return False
        try:
            s.proc = self.spawn(h, helper_env(h, self.close_at))
        except Exception as e:
            s.proc, s.state = None, "off"
            self.say(f"WARNING: {h.title} could not be started ({type(e).__name__}: {e}). "
                     f"The trading system runs without it; start it by hand if wanted: py -3.13 -m {h.module}")
            return False
        s.state = "running"
        return True

    # ── once a second ───────────────────────────────────────────────────────────────────────────────────────────
    def tick(self):
        self._guard(self._tick)

    def _tick(self):
        if not self.stopping and self.close_at is not None and self.now() >= self.close_at \
                and any(s.state in ("running", "waiting") for s in self.sts):
            self._begin_stop(at_close=True)
        for s in self.sts:
            if s.state == "stopping":
                self._advance(s)
            elif s.state == "running" and s.proc.poll() is not None:
                self._died(s)
            elif s.state == "waiting" and self.clock() >= s.due:
                if self._start(s):
                    self.say(f"{s.h.title} started again (pid {s.proc.pid})")

    def _died(self, s):
        code = s.proc.returncode
        if s.restarts >= MAX_RESTARTS:
            s.state = "off"
            self.say(f"WARNING: {s.h.title} exited again (code {code}) after {MAX_RESTARTS} restarts: left off for "
                     f"today. The trading system is not affected. By hand: py -3.13 -m {s.h.module}")
            return
        wait = BACKOFF_S[min(s.restarts, len(BACKOFF_S) - 1)]
        s.restarts += 1
        s.due = self.clock() + wait
        s.state = "waiting"
        self.say(f"{s.h.title} exited (code {code}) — restart {s.restarts} of {MAX_RESTARTS} in {wait:.0f} s")

    # ── stop ────────────────────────────────────────────────────────────────────────────────────────────────────
    def _begin_stop(self, at_close):
        self.stopping = True
        self.stop_t0 = self.clock()
        names = []
        for s in self.sts:
            if s.state == "waiting":                     # it was down and waiting for a restart: nothing to stop
                s.state = "done"
            elif s.state == "running":
                s.state, s.phase = "stopping", 0
                s.grace = SELF_STOP_S if (at_close and s.h.stops_itself) else 0.0
                names.append(s.h.title)
        if names:
            self.say((f"{self.close_at.strftime('%H:%M')} close: " if at_close else "")
                     + f"asking the helpers to finish their work and stop: {', '.join(names)}")

    def _advance(self, s):
        h, p = s.h, s.proc
        if p is None or p.poll() is not None:
            s.state = "done"
            if s.stop_made:                              # our own request was not picked up: never leave it behind
                try:
                    os.remove(self._path(h.stop_file))
                except OSError:
                    pass
                s.stop_made = False
            if p is not None:
                self.say(f"{h.title} stopped (exit code {p.returncode})")
            return
        now = self.clock()
        if s.phase == 0 and now - self.stop_t0 >= s.grace:
            s.phase, s.mark = 1, now
            if h.stop_file:
                path = self._path(h.stop_file)
                try:
                    if not os.path.exists(path):
                        with open(path, "x", encoding="utf-8") as f:
                            f.write("stop requested by run_apex.py\n")
                        s.stop_made = True
                except OSError as e:
                    self.say(f"{h.title}: its stop file could not be created ({type(e).__name__}); "
                             f"it is terminated after {GRACEFUL_S:.0f} s if it has not stopped")
            else:
                s.mark = now - GRACEFUL_S                # no stop signal of its own: straight to terminate
        if s.phase == 1 and now - s.mark >= GRACEFUL_S:
            s.phase, s.mark = 2, now
            self.say(f"{h.title} did not stop" + (f" within {GRACEFUL_S:.0f} s of being asked" if h.stop_file else " by itself")
                     + f": terminating pid {p.pid} (started by this launcher)")
            self._hard(p.terminate)
        elif s.phase == 2 and now - s.mark >= KILL_S:
            s.phase = 3
            self._hard(p.kill)

    @staticmethod
    def _hard(fn):
        try:
            fn()
        except OSError:
            pass

    def request_stop(self):
        """Ask every running helper to stop now (its stop file is created at once). Returns at once."""
        self._guard(self._request_stop)

    def _request_stop(self):
        if not self.stopping:
            self._begin_stop(at_close=False)
        for s in self.sts:
            if s.state == "stopping":
                self._advance(s)

    def stop_all(self, timeout_s=None):
        """Stop every helper this launcher started and wait for it: asked first, terminated after GRACEFUL_S, and at
        timeout_s whatever is still running is terminated, then killed. Only pids this launcher started. Never raises
        (a Ctrl+C during the wait cuts it short and terminates them)."""
        try:
            self._guard(self._stop_all, STOP_ALL_S if timeout_s is None else timeout_s)
        except KeyboardInterrupt:
            pass
        finally:
            for s in self.sts:
                p = s.proc
                if p is not None and p.poll() is None:
                    self._hard(p.terminate)
                    try:
                        p.wait(timeout=KILL_S)
                    except Exception:
                        self._hard(p.kill)
                if s.state == "stopping":                # says "stopped" and removes a stop file left behind
                    self._guard(self._advance, s)
                if s.state in ("running", "waiting", "stopping"):
                    s.state = "done"

    def _stop_all(self, timeout_s):
        self._request_stop()
        end = self.clock() + timeout_s
        while not self.done and self.clock() < end:
            self.sleep(0.2)
            for s in self.sts:
                if s.state == "stopping":
                    self._advance(s)
