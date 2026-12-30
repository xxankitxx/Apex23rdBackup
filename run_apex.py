"""
ApexOptions — one entry point.  PAPER TRADING ONLY: no order is ever sent.

  python run_apex.py check                       installation check only, no broker connection
  python run_apex.py session  [--profile p2]     save today's Breeze session token (once a day)
  python run_apex.py preflight [--profile p2]    checks before the open: GO / NO-GO
  python run_apex.py live     [--profile p2]     live data from Breeze, paper trades
  python run_apex.py sim      [--speed 10] [--days 1] [--seed 7] [--record] [--continue]
                                                 synthetic market, no login (try it now);
                                                 every run starts fresh at ₹1,00,000 in its own
                                                 folder data/sim/<YYYYmmdd-HHMMSS>/ (--continue
                                                 resumes the most recent run instead)
  python run_apex.py replay data/ticks/2026-10-19.jsonl.gz [--speed 10]
  python run_apex.py acceptance data/ticks/2026-10-19.jsonl.gz [--fast]   replay + behaviour checks (D-119): PASS before any
                                                 code change trades live
  python run_apex.py learn  [--mode m | --dir D] re-run the after-close learning step
  python run_apex.py report [--mode m | --dir D] print today's paper trades + learning report

Dashboard: http://127.0.0.1:8780   (MYTHOS keeps 8765; both can run together)

The supervisor creates the shared memory, starts FEED, ENGINE and GATEWAY as
separate processes, restarts the live feed if it dies, and on Ctrl+C asks
everything to stop cleanly (books are saved, the day is learned after the close).
Every sim run gets its own folder data/sim/<YYYYmmdd-HHMMSS>/ (a fresh ₹1,00,000 and a
fresh learning state; --continue resumes the latest), and every replay run gets
its own folder data/replay/<file-stem>/<YYYYmmdd-HHMMSS>/ (printed at start), so a
second replay of the same day never stacks on the first (C-20) and neither ever
touches the live paper account's record.  learn/report --dir <that folder>.

13 Dec: `live` also starts the Forecast Lab (apex/companions.py) as its own process, asks it to finish at the close
(15:45, from config.session_clock) and then stops by itself about five minutes later, once the engine has closed and
learned the day.  --no-helpers / APEX_HELPERS=0: no Forecast Lab.  --stay-open / APEX_AUTO_CLOSE=0: runs until Ctrl+C.
"""
import argparse
import getpass
import json
import os
import re
import socket
import subprocess
import sys
import time
import urllib.parse
import webbrowser

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)


def data_dir_for(mode):
    if mode == "live":
        return os.path.join(ROOT, "data")
    return os.path.join(ROOT, "data", mode)


def sim_run_dir(resume=False, stamp=None):
    """data/sim/<YYYYmmdd-HHMMSS>/ — one fresh folder per simulator run, so a new run never reloads the
    last run's paper books (the simulator always plays the same date, so books saved under that date
    used to be reloaded and capital carried over from run to run). resume=True reuses the latest run."""
    base = data_dir_for("sim")
    if resume:
        last = latest_sim_dir()
        if last:
            return last
    return os.path.join(base, stamp or time.strftime("%Y%m%d-%H%M%S"))


def latest_sim_dir():
    """The most recent sim run folder (names sort by time), or None."""
    base = data_dir_for("sim")
    try:
        runs = sorted(d for d in os.listdir(base)
                      if len(d) == 15 and d[8] == "-" and d.replace("-", "").isdigit()
                      and os.path.isdir(os.path.join(base, d)))
    except OSError:
        return None
    return os.path.join(base, runs[-1]) if runs else None


def replay_run_dir(path, stamp=None):
    """data/replay/<file-stem>/<YYYYmmdd-HHMMSS>/ — one fresh folder per replay run (C-20)."""
    stem = os.path.basename(path)
    for ext in (".gz", ".jsonl", ".json"):
        if stem.endswith(ext):
            stem = stem[: -len(ext)]
    stamp = stamp or time.strftime("%Y%m%d-%H%M%S")
    return os.path.join(data_dir_for("replay"), stem or "replay", stamp)


def live_policy_defaults(env):
    """Activate the owner's live paper ledgers and comparison, never for replay or sim.

    An explicit feature or comparison selection takes precedence. Setting
    APEX_SUMMIT_LIVE=0 restores the prior standalone Summit launch, up to 23 Dec; from 24 Dec it only leaves out
    conductor_y23 (a live start then also needs
    APEX_ALLOW_OVERRIDES=1, see live_policy_gate).
    """
    # Owner requested both on 28 Dec after Doc 214. Keep explicit session
    # overrides and the individual components' strict opt-in checks.
    env.setdefault("APEX_SHADOW24", "1")
    env.setdefault("APEX_THREAD_BOOST", "1")
    if "APEX_SUMMIT_FEATURES" not in env and "APEX_SUMMIT_COMPARISON" not in env:
        env.setdefault("APEX_SUMMIT_LIVE", "entry_plan_pressure")


LIVE_OVERRIDES = ("APEX_SUMMIT_FEATURES", "APEX_SUMMIT_COMPARISON", "APEX_RULE_TODAY", "APEX_VETO_OFF",
                  "APEX_SUMMIT_FROM", "APEX_SUMMIT_DIR", "APEX_PAIR_FROM")
LIVE_POLICY = "entry_plan_pressure"


def live_overrides(env):
    """Environment settings that would change which account trades live, or under which rules (docs/179 F-17).

    These exist for replays and research. Left set in a shell they silently change a live session, so a live start
    stops on any of them unless APEX_ALLOW_OVERRIDES=1 says the owner means it. Returns [(name, value)]."""
    found = [(k, env[k]) for k in LIVE_OVERRIDES if env.get(k) not in (None, "")]
    if env.get("APEX_SUMMIT_LIVE", LIVE_POLICY) != LIVE_POLICY:
        found.append(("APEX_SUMMIT_LIVE", env["APEX_SUMMIT_LIVE"]))
    return found


def live_policy_gate(env):
    """True when the live start may go on. Prints the policy in force, or the settings that stopped it."""
    found = live_overrides(env)
    if not found:
        print(f"  [OK]   Live policy: {LIVE_POLICY} (launcher default, no override set)")
        return True
    listed = ", ".join(f"{k}={v}" for k, v in found)
    if env.get("APEX_ALLOW_OVERRIDES") == "1":
        print(f"  [WARN] LIVE POLICY OVERRIDDEN by {listed} (APEX_ALLOW_OVERRIDES=1)")
        return True
    print(f"  [STOP] These settings would change the live account or its rules: {listed}.\n"
          "         They are meant for replays. Clear them, or set APEX_ALLOW_OVERRIDES=1 if you mean it.")
    return False


def child_env(mode, data_dir=None):
    env = dict(os.environ)
    if mode == "live":
        live_policy_defaults(env)
    env["APEX_DATA"] = data_dir or data_dir_for(mode)
    env["APEX_LAUNCH_MODE"] = mode
    env["PYTHONUNBUFFERED"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    # 13 Nov: one math-library thread per process, as the replays run. numpy's OpenBLAS pool otherwise spins on
    # every core for the engine's small per-tick arrays and slows the other processes; an explicit setting wins.
    for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        env.setdefault(k, "1")
    return env


LIVE_FIRST = ("apex.feed_breeze", "apex.engine_main")      # in live mode these two run above normal priority


def spawn_flags(module, mode):
    """10 Nov (docs/41): on 10 Nov four replays and research jobs on the same machine made the engine step three to
    four times slower. The live feed and engine now run above normal priority, so other work on the machine waits
    for them, not the other way round. Windows only; elsewhere 0."""
    if mode == "live" and module in LIVE_FIRST:
        return getattr(subprocess, "ABOVE_NORMAL_PRIORITY_CLASS", 0)
    return 0


def parse_ps_processes(out):
    """[(pid, command line)] from lines of "pid|command line" (the PowerShell query of busy_python)."""
    rows = []
    for line in out.splitlines():
        pid, sep, cmd = line.strip().partition("|")
        if sep and pid.strip().isdigit():
            rows.append((int(pid), cmd))
    return rows


def parse_wmic_processes(out):
    """[(pid, command line)] from `wmic ... /format:csv` (node,command line,pid)."""
    rows = []
    for line in out.splitlines():
        parts = line.strip().split(",")
        if len(parts) >= 3 and parts[-1].isdigit():
            rows.append((int(parts[-1]), ",".join(parts[1:-1])))
    return rows


PS_PROCESSES = ("Get-CimInstance Win32_Process -Filter \"Name like 'py%'\" | "
                "ForEach-Object { '{0}|{1}' -f $_.ProcessId, $_.CommandLine }")


def busy_python(own_pids=(), run=None):
    """Other Python processes on this machine (replays, research, tests), as (pid, command line) pairs. Used once at
    a live start to warn. Never raises. Returns None when the process list cannot be read.
    15 Nov (review): it asked `wmic`, which newer Windows no longer ships, and read its absence as "nothing is running",
    so the warning could never show. PowerShell is asked first, wmic second; "could not look" is said, not hidden."""
    run = subprocess.run if run is None else run
    rows = None
    try:
        r = run(["powershell", "-NoProfile", "-NonInteractive", "-Command", PS_PROCESSES],
                capture_output=True, text=True, errors="replace", timeout=30)   # a byte the code page lacks is not a failure
        if r.returncode == 0:
            rows = parse_ps_processes(r.stdout)
    except Exception:
        rows = None
    if rows is None:
        try:
            r = run(["wmic", "process", "where", "name like 'py%'", "get", "ProcessId,CommandLine", "/format:csv"],
                    capture_output=True, text=True, errors="replace", timeout=15)
            if r.returncode != 0:
                return None
            rows = parse_wmic_processes(r.stdout)
        except Exception:
            return None
    # The engine's own comparison worker is part of the system, not a stray heavy job.
    return [(pid, cmd[:160]) for pid, cmd in rows
            if pid not in own_pids and pid != os.getpid() and "run_apex" not in cmd
            and "doc210.live_worker" not in cmd]


def spawn(module, args, mode, data_dir=None):
    return subprocess.Popen([sys.executable, "-m", module] + args, cwd=ROOT, env=child_env(mode, data_dir),
                            creationflags=spawn_flags(module, mode))


STALE_S = 10.0          # a heartbeat older than this in market hours is reported (C-08)
STALE_GRACE_S = 60.0    # a process that has not beaten at all yet gets this long (login, registry)
STALE_EVERY_S = 60.0    # ... and each warning repeats at most once a minute
ENGINE_HUNG_S = 120.0   # 15 Nov: an engine whose heartbeat stood still this long in market hours is stopped and restarted
ENGINE_RESET_S = 600.0  # 15 Nov: engine restarts are counted inside this window ...


def engine_wait(n):
    """... and the n-th restart inside it waits this many seconds: the first is immediate, then 5, 10, ... up to 60.
    15 Nov (review): a crashing engine used to be restarted every second, for ever, with no pause."""
    return 0.0 if n <= 1 else min(5.0 * (n - 1), 60.0)


def engine_hung(now_ns, hb_ns, spawned_ns, hung_s=None):
    """Seconds the engine has been hung, or None. Hung = it HAS beaten since this engine process was started and has
    then stood still for ENGINE_HUNG_S. An engine that never beat since its start (still loading, or refusing to start
    the day) is not restarted: a restart would not help it, and the STALE warning already says so.
    15 Nov (review): the supervisor only warned on a stale heartbeat, so a hung engine stayed hung with trades open."""
    hb = int(hb_ns or 0)
    if hb <= int(spawned_ns or 0):
        return None
    age = (int(now_ns) - hb) / 1e9
    return age if age >= (ENGINE_HUNG_S if hung_s is None else hung_s) else None


def stale_report(now_ns, engine_hb_ns, feed_hb_ns, started_ns):
    """[(name, age_s)] for every heartbeat that is stale. A heartbeat of 0 (never beat)
    is measured from the supervisor start and only after STALE_GRACE_S."""
    out = []
    for name, hb in (("ENGINE", engine_hb_ns), ("FEED", feed_hb_ns)):
        hb = int(hb or 0)
        if hb > 0:
            age = (now_ns - hb) / 1e9
            if age > STALE_S:
                out.append((name, age))
        else:
            age = (now_ns - started_ns) / 1e9
            if age > STALE_GRACE_S:
                out.append((name, age))
    return out


PAUSE_S = 3.0           # 10 Nov: an engine heartbeat that stood still this long and then resumed is reported too


def pause_report(state, now_ns, hb_ns, pause_s=None):
    """10 Nov: on 9 Nov the engine stood still for up to 8.5 s per step, dozens of times, and the supervisor said
    nothing: every pause was under STALE_S. Call once a second with a dict kept between calls; returns the length of
    a pause (seconds) at the moment the heartbeat moves again, else None. Pauses over STALE_S are still reported
    while they last by stale_report()."""
    pause_s = PAUSE_S if pause_s is None else pause_s
    hb = int(hb_ns or 0)
    if hb <= 0:
        return None
    age = (now_ns - hb) / 1e9
    if hb == state.get("hb"):
        if age > pause_s:
            state["max"] = max(state.get("max", 0.0), age)
        return None
    out = state.pop("max", None)                 # the heartbeat moved: report the pause that just ended
    state["hb"] = hb
    if age > pause_s:                            # it moved, but is already old again
        state["max"] = age
    return out


def in_market_hours(config, now):
    return (config.is_trading_day(now.date())
            and config.mins(config.MARKET_OPEN) <= config.hm(now) <= config.mins(config.MARKET_CLOSE))


def wait_for(p, deadline):
    while p.poll() is None and time.time() < deadline:
        time.sleep(0.2)
    return p.poll() is not None


FEED_STOP_S = 12.0      # the feed gets this long to stop cleanly ...
ENGINE_STOP_S = 180.0   # ... then the engine gets its OWN deadline (books + learning, C-09). 10 Nov: was 20 s; the
                        # engine now also closes and learns the day at a stop after the flatten time
STOP_FORCE_PRESSES = 3  # Ctrl+C presses in all before a still-saving engine is terminated
FEED_RESET_S = 600.0    # a feed that has run this long resets the restart counter (C-78)


def stop_children(procs, say=print, feed_s=None, engine_s=None):
    """After ctrl.stop is set: wait for the feed, then give the engine its own deadline,
    and only then terminate whatever is still running (gateway, a hung child).

    10 Nov: a second Ctrl+C no longer terminates anything. On 9 Nov it killed the engine in the middle of its stop
    save: a torn temporary file, the day neither closed nor learned, the tape without its end marker. Now the first
    extra Ctrl+C only says what the engine is doing and how long it still has; it takes STOP_FORCE_PRESSES presses
    in all (the one that started the stop included) to cut the wait short."""
    feed_s = FEED_STOP_S if feed_s is None else feed_s
    engine_s = ENGINE_STOP_S if engine_s is None else engine_s
    presses = 1                            # the Ctrl+C (or the end of the run) that brought us here
    stages = [("feed", "FEED", feed_s), ("engine", "ENGINE", engine_s)]
    i, deadline, told = 0, None, 0.0
    while i < len(stages):
        key, name, secs = stages[i]
        try:
            if key not in procs:
                i += 1
                continue
            if deadline is None:
                deadline, told = time.time() + secs, time.time()
            while procs[key].poll() is None and time.time() < deadline:
                time.sleep(0.2)
                if key == "engine" and time.time() - told >= 10.0:
                    told = time.time()
                    say(f"waiting for the ENGINE to save the books and close the day "
                        f"({max(deadline - time.time(), 0):.0f} s left) - do not close this window")
            if key == "engine" and procs[key].poll() is None:
                say(f"ENGINE did not stop within {engine_s:.0f} s — terminating it")
            i, deadline = i + 1, None
        except KeyboardInterrupt:
            presses += 1
            if presses >= STOP_FORCE_PRESSES:
                say("Ctrl+C again — terminating without waiting (the books file on disk is the last complete save)")
                break
            left = max((deadline or time.time()) - time.time(), 0)
            say(f"Ctrl+C ignored: the {name} is still stopping ({left:.0f} s left); the ENGINE must finish saving the "
                f"books. Press Ctrl+C once more only if it is truly stuck")
    for p in procs.values():
        if p.poll() is None:
            p.terminate()
    for p in procs.values():
        try:
            p.wait(timeout=5)
        except Exception:
            p.kill()


def create_shared(Table, StateBlob, data_dir, tries=3, wait_s=1.5, sleep=time.sleep):
    """Create the shared table and state blob. On Windows a name another process still has open cannot be created
    again (FileExistsError), even after unlink. The Forecast Lab maps the table only for about a millisecond each
    second, so try 3 times over 3 s; then exit with a message that names the Forecast Lab, its pid and its STOP file.
    This never creates the STOP file itself."""
    for i in range(tries):
        t = None
        try:
            t = Table(create=True)
            b = StateBlob(create=True)
            return t, b
        except FileExistsError:
            if t is not None:
                t.close()                             # never hold our own half-made segment while we wait
            if i < tries - 1:
                sleep(wait_s)
    lab_dir = os.path.join(data_dir, "forecast_lab")
    pid = None
    try:
        with open(os.path.join(lab_dir, "live.lock"), encoding="utf-8") as f:
            pid = (json.loads(f.read(4096) or "null") or {}).get("pid")
    except (OSError, ValueError, AttributeError):
        pass
    who = f"the Forecast Lab (pid {pid})" if pid else "the Forecast Lab"
    sys.exit(f"Another process still holds the ApexOptions shared memory. If {who} is running, stop it by creating "
             f"the file {os.path.join(lab_dir, 'STOP')}, wait 5 seconds and start again. Otherwise close the old "
             "console (Task Manager: python.exe) and retry.")


def start_helpers(mode, data_dir, say, config, helpers=None, stay_open=False, now=None):
    """13 Dec (owner: "I want forecast and other things to run automatically ... whenever it is 3.45 PM, I want them
    to automatically wrap up and close"): the helpers of apex/companions.py (the Forecast Lab), started beside the
    feed, engine and gateway as separate processes. Returns (companions or None, the close time or None when this
    launcher does not end by itself). helpers: True for --helpers, False for --no-helpers, None for neither.
    Never raises: a fault here is one line and the trading system starts without the helpers."""
    try:
        from apex import companions as C
        now = now or config.now_ist()
        trading = config.is_trading_day(now.date())
        close_at = C.close_time(config, now.date()) if mode == "live" else None      # the one session clock
        auto = close_at if (close_at is not None and trading and now < close_at
                            and C.auto_close_wanted(mode, stay_open)) else None
        want, why = C.wanted(mode, helpers)
        if want and mode == "live" and not trading and helpers is not True:
            want, why = False, "not a trading day"
        if not want:
            if why:
                say(f"helpers not started ({why}): the Forecast Lab is off unless started by hand")
            return None, auto
        comp = C.Companions(C.HELPERS, data_dir, say=say, close_at=close_at, spawn=lambda h, extra: subprocess.Popen(
            [sys.executable, "-m", h.module, *h.args], cwd=ROOT, env=dict(child_env(mode, data_dir), **extra)))
        comp.start_all()
        for s in comp.sts:
            if s.state == "running":
                say(f"{s.h.title} started with the system (pid {s.proc.pid})"
                    + (f"; it stops by itself at {close_at.strftime('%H:%M')}" if close_at is not None else ""))
        return comp, auto
    except Exception as e:
        say(f"helpers not started ({type(e).__name__}: {e}); the trading system is not affected")
        return None, None


def calendar_warning(config, now):
    """Incomplete annual coverage is advisory. Known closures and contract checks still apply."""
    gaps = config.holiday_coverage_gaps(now)
    if gaps:
        years = ", ".join(map(str, gaps))
        return (f"[WARN] NSE holiday calendar incomplete for {years}. Continuing with known closures. "
                "Trading days and expiry dates in those years are provisional.")
    return ""


def _sample_host(stop, log_dir, now_ist):
    """Load optional Windows counters and do all their I/O on the sampler thread."""
    try:
        if stop.is_set():
            return
        from apex import host_perf
        host_perf.record(stop, log_dir, now_ist)
    except Exception:
        pass


def _stop_host(stop):
    """Signal only. Never wait for a provider or log disk before stopping the children."""
    if stop is not None:
        try:
            stop.set()
        except Exception:
            pass


def _stamp_live_policy(data_dir, opening, *, inherited=None):
    """Use the environment the engine child actually receives, before subscriptions."""
    try:
        from apex.conductor.evolution_round import capture_open
        return capture_open(data_dir, opening, engine_env=child_env("live", data_dir), inherited=inherited)
    except Exception as exc:
        print(f"  [WARN] Round record of today's trading rules not written ({type(exc).__name__}: {exc}). "
              "Paper startup continues.", flush=True)


def _roll_policy(config, data_dir, stamped, now, launch_id):
    """A launcher left up overnight gets a new dated witness before opening.

    Never hash files during trading. If the entire pre-open period was missed,
    report the missing witness instead of manufacturing one after the fact.
    """
    today = now.date()
    if today <= stamped:
        return stamped
    if config.is_trading_day(today):
        if launch_id and (now.hour, now.minute) < config.MARKET_OPEN:
            _stamp_live_policy(data_dir, now, inherited=launch_id)
        else:
            print(f"  [WARN] No pre-open round witness on rollover to {today}.", flush=True)
    return today


def supervise(mode, feed_args, speed=1.0, open_browser=True, data_dir=None, helpers=None, stay_open=False):
    data_dir = data_dir or data_dir_for(mode)
    os.environ["APEX_DATA"] = data_dir
    if mode == "live":
        # A previous launch's same-day report must not impersonate this run.
        os.environ["APEX_SHADOW24_AFTER"] = str(time.time())
    from apex import config
    from apex.table import StateBlob, Table
    if mode == "live" and not config.is_trading_day(config.now_ist().date()):
        print(f"\n  WARNING: today ({config.now_ist().date()}) is an NSE holiday / not a trading day — "
              "no market data will arrive (C-92).\n", flush=True)
    if mode in ("replay", "sim"):
        print(f"  {mode} run folder: {data_dir}", flush=True)
    if port_busy(config.PORT):
        sys.exit(f"Port {config.PORT} is busy — is another ApexOptions running?")
    if mode == "live":
        opening = config.now_ist()
        # Before the engine, the feed or any subscription exists, so it costs the session nothing. Taken on
        # every live start before the close: a late start keeps its day and a changed restart is always seen.
        launch_id = _stamp_live_policy(data_dir, opening)
        stamped = opening.date()
    t, b = create_shared(Table, StateBlob, data_dir)
    t.set("speed", speed)
    feed_mod = {"live": "apex.feed_breeze", "sim": "apex.feed_sim", "replay": "apex.feed_replay"}[mode]

    def cred_mtime():
        """the credentials file's modified time (a stat only: the file is never opened or printed here), live only."""
        if mode != "live":
            return None
        try:
            from apex import feed_breeze as _fb
            return _fb.credentials_mtime(feed_args[0] if feed_args else "")
        except Exception:
            return None
    # 15 Nov (review): the time on the file just BEFORE each feed start. A refused login then waits for a change
    # against THAT time. It used to take the baseline after the feed had already died, so a token saved in those few
    # seconds became the baseline and the supervisor waited for a change that never came.
    feed_cred = {"m": cred_mtime()}
    procs = {
        "feed": spawn(feed_mod, feed_args, mode, data_dir),
        "engine": spawn("apex.engine_main", [mode], mode, data_dir),
        "gateway": spawn("apex.gateway", [], mode, data_dir),
    }
    if mode == "live":                                   # 10 Nov: other heavy work on this machine slows the engine
        others = busy_python({p.pid for p in procs.values()})
        if others is None:
            print("\n  NOTE: the list of other processes could not be read, so the check for heavy jobs "
                  "(replays, tests, research) did not run.\n", flush=True)
        heavy = [c for _, c in others or [] if any(k in c for k in ("replay", "pytest", "research", "batch"))]
        if heavy:
            print(f"\n  WARNING: {len(heavy)} replay / test / research process(es) are running on this machine. On 10 Nov "
                  "such jobs made the engine step 3 to 4 times slower. Stop them before the open:", flush=True)
            for c in heavy[:8]:
                print(f"    {c}", flush=True)
            print("", flush=True)
    started_ns = time.time_ns()
    feed_started = time.time()
    last_warn = {}
    pause = {}
    try:
        slog = open(os.path.join(config.LOG_DIR, "supervisor.log"), "a", encoding="utf-8")
    except Exception:
        slog = None

    def say(msg):
        line = f"{time.strftime('%Y-%m-%d %H:%M:%S')} SUPERVISOR {msg}"      # 10 Nov: dated
        print(line, flush=True)
        try:
            slog.write(line + "\n"); slog.flush()
        except Exception:
            pass
    url = f"http://{config.HOST}:{config.PORT}"
    print(f"\n  ApexOptions [{mode.upper()} · PAPER]  dashboard: {url}\n  Ctrl+C to stop.\n", flush=True)
    # 13 Dec: the helpers (the Forecast Lab), after the feed, engine and gateway are already started
    launched_at = config.now_ist()
    if mode == "live":
        warning = calendar_warning(config, launched_at)
        if warning:
            say(warning)
    comp, auto_close_at = start_helpers(mode, data_dir, say, config, helpers, stay_open, now=launched_at)
    if auto_close_at is not None:
        from apex import companions as _C
        say(f"this window stops by itself about {_C.AUTO_CLOSE_AFTER_S / 60:.0f} minutes after the "
            f"{auto_close_at.strftime('%H:%M')} close, once the engine has closed and learned the day "
            "(--stay-open keeps it running)")
    elif mode == "live":
        say("this window does not stop by itself today (started after the close, not a trading day, or switched off): "
            "Ctrl+C to stop")
    close_wait_said = 0.0
    if open_browser:
        time.sleep(1.5)
        try:
            webbrowser.open(url)
        except Exception:
            pass
    restarts = 0
    login_wait = {}                              # 13 Nov: state while the feed waits for a fresh session token
    eng = {"n": 0, "last": 0.0, "due": None, "spawned_ns": time.time_ns()}   # 15 Nov: the engine's restarts and its start
    host_stop = None
    awake = None
    try:
        if mode == "live":
            try:                                # 23 Dec: this thread lives as long as the session (apex/awake.py)
                from apex import awake
                say("standby is blocked while this window runs" if awake.hold() else
                    "Windows refused the keep-awake request: keep the laptop from sleeping")
            except Exception:
                pass
        if mode == "live" and sys.platform == "win32":
            try:
                import threading
                host_stop = threading.Event()
                threading.Thread(target=_sample_host, args=(host_stop, config.LOG_DIR, config.now_ist),
                                 name="host-perf", daemon=True).start()
            except Exception:
                _stop_host(host_stop)           # even if start failed after launching the thread
        while True:
            time.sleep(1.0)
            if comp is not None:
                comp.tick()                     # 13 Dec: helper restarts and their stop at the close; never raises
            if procs["engine"].poll() is not None:
                if mode == "live":
                    if eng["due"] is None:      # 15 Nov: the first restart is at once; a crash loop backs off
                        eng["n"] = eng["n"] + 1 if time.time() - eng["last"] < ENGINE_RESET_S else 1
                        wait = engine_wait(eng["n"])
                        eng["due"] = time.time() + wait
                        say(f"ENGINE exited (code {procs['engine'].returncode}) — restarting"
                            + (f" in {wait:.0f} s (restart {eng['n']} within {ENGINE_RESET_S / 60:.0f} minutes)" if wait else "")
                            + " (books are on disk)")
                    if time.time() >= eng["due"]:
                        procs["engine"] = spawn("apex.engine_main", [mode], mode, data_dir)
                        eng.update(due=None, last=time.time(), spawned_ns=time.time_ns())
                else:
                    break                       # sim/replay finished and learned
            if procs["gateway"].poll() is not None:
                procs["gateway"] = spawn("apex.gateway", [], mode, data_dir)
            if mode == "live" and restarts and time.time() - feed_started >= FEED_RESET_S:
                restarts = 0                    # a feed that has stayed up 10 min starts afresh
            waiting_token = False
            if procs["feed"].poll() is not None and mode == "live" and procs["feed"].returncode == 3:
                waiting_token = True
                # 13 Nov (R13 idea 8): the broker refused today's session token. Restarting cannot help until the
                # owner saves a fresh one, so wait for the credentials file to change (stat only, never read here).
                if login_wait.get("m0", "unset") == "unset":
                    login_wait["m0"] = feed_cred["m"]            # as it stood when the refused feed was started
                    say("FEED login refused: today's session token is expired or wrong. Leave this window open. In a second "
                        "window, in this folder, run:  py -3.13 run_apex.py session" + (f" --profile {feed_args[0]}" if feed_args and feed_args[0] else "")
                        + "  and paste the new value. The feed starts again by itself within about 10 s")
                if time.time() - login_wait.get("t", 0.0) >= 10.0:
                    login_wait["t"] = time.time()
                    if cred_mtime() != login_wait["m0"]:
                        login_wait.clear()
                        say("FEED credentials changed: starting the feed")
                        feed_cred["m"] = cred_mtime()
                        procs["feed"] = spawn(feed_mod, feed_args, mode, data_dir)
                        feed_started = time.time()
            # 15 Nov (review): the token wait used to `continue` here, which also skipped the ENGINE heartbeat warnings
            # below for as long as it lasted. Now only the feed restart and the FEED stale line are skipped.
            if procs["feed"].poll() is not None and mode == "live" and not waiting_token:
                restarts += 1
                if restarts > 20:
                    say("FEED keeps dying — see data/logs/feed.log")
                    time.sleep(30)
                say(f"FEED exited (code {procs['feed'].returncode}) — restarting")
                time.sleep(min(5 * restarts, 60))
                feed_cred["m"] = cred_mtime()
                procs["feed"] = spawn(feed_mod, feed_args, mode, data_dir)
                feed_started = time.time()
            if mode == "live":
                # C-08: a stale heartbeat is warned about. 15 Nov: an engine hung for ENGINE_HUNG_S is also restarted
                try:
                    wall = config.now_ist()
                    if wall.date() > stamped:
                        stamped = _roll_policy(config, data_dir, stamped, wall, launch_id)
                    if in_market_hours(config, wall):
                        hung = engine_hung(time.time_ns(), t.c("engine_hb_ns"), eng["spawned_ns"])
                        if hung is not None and procs["engine"].poll() is None:
                            say(f"ENGINE HUNG: no heartbeat for {hung:.0f} s. Stopping it; it restarts from the books on disk")
                            procs["engine"].terminate()
                        p = pause_report(pause, time.time_ns(), t.c("engine_hb_ns"))
                        if p is not None:
                            say(f"ENGINE heartbeat paused {p:.1f} s and resumed — the engine stood still that long "
                                f"(see the SLOW TICK lines in data/logs/engine.log)")
                        for name, age in stale_report(time.time_ns(), t.c("engine_hb_ns"),
                                                      t.c("feed_hb_ns"), started_ns):
                            if name == "FEED" and waiting_token:       # already said: waiting for a fresh token
                                continue
                            if time.time() - last_warn.get(name, 0.0) >= STALE_EVERY_S:
                                last_warn[name] = time.time()
                                fs = int(t.c("feed_state"))
                                if name == "FEED" and fs in (3, 4):      # 13 Nov (R13 idea 6): say what is happening
                                    say(f"FEED reconnecting: no market data for {age:.0f} s (network or broker). "
                                        f"Entries are paused; open trades wait for fresh quotes.")
                                else:
                                    say(f"{name} STALE {age:.0f} s — heartbeat not advancing (see data/logs/{name.lower()}.log)")
                except Exception:
                    pass
            if auto_close_at is not None:       # 13 Dec: the launcher ends by itself once the day is closed
                try:
                    from apex import companions as _C
                    hb = int(t.c("engine_hb_ns") or 0)
                    verdict = _C.launcher_close(config.now_ist(), auto_close_at, launched_at,
                                                (time.time_ns() - hb) / 1e9 if hb > 0 else None,
                                                procs["engine"].poll() is None)
                except Exception:
                    verdict = None
                if verdict == "close":
                    say("the session is over and the engine has closed the day: stopping by itself — the feed first, "
                        "then the engine saves the books, then the dashboard; please wait")
                    break
                if verdict == "wait" and time.time() - close_wait_said >= 300.0:
                    close_wait_said = time.time()
                    say("the session is over but the ENGINE is still busy or not answering (no fresh heartbeat): "
                        "not stopping it. This window closes by itself when the engine is done; Ctrl+C stops it now")
    except KeyboardInterrupt:
        say("stop requested (Ctrl+C) — the feed stops first, then the engine saves the books; please wait")
    finally:
        _stop_host(host_stop)
        t.set("stop", 1)
        if awake is not None:
            awake.release()                     # never raises
        if comp is not None:
            comp.request_stop()                 # 13 Dec: the helpers are asked now (returns at once) ...
        # the feed first, then the engine on its OWN deadline: the engine saves the books and
        # writes the learning record after the feed is gone, and nothing is terminated
        # before the engine has had its full time (C-09)
        try:
            stop_children(procs, say)
        finally:
            if comp is not None:
                comp.stop_all()                 # ... and waited for only after the engine has saved; by pid, ours only
        t.close(); b.close(); t.unlink(); b.unlink()
        try:
            slog.close()
        except Exception:
            pass
        print(f"stopped. Paper books: {os.path.join(data_dir, 'paper')}", flush=True)
        if mode == "live":
            try:                                # nothing here may change how a session ends
                ended = config.now_ist()
                session, after = _stopped_session(config, opening, ended)
                if session is None:
                    print("No trading session to report. No scorecard written.", flush=True)
                elif after and _review_near_open(config, ended):
                    print(f"Deferring {session} review to the next close. Insufficient time before opening.", flush=True)
                elif after:
                    scorecard_after_close(data_dir, day=session)
                else:
                    print("Stopped early. Saving the dated interim scorecard only.", flush=True)
                    scorecard_after_close(data_dir, partial_day=session)
            except Exception as exc:
                print(f"  [WARN] Session report unavailable ({type(exc).__name__}: {exc}).", flush=True)


def _stopped_session(config, opening, ended):
    """Return (date, complete). Never let an early or holiday stop rewrite the latest older journal."""
    from datetime import timedelta
    start, day = opening.date(), ended.date()
    minute = (ended.hour, ended.minute)
    if day < start:
        return None, False
    if minute >= getattr(config, "MARKET_OPEN", (9, 15)) and config.is_trading_day(day):
        return day.isoformat(), minute >= getattr(config, "MARKET_CLOSE", (15, 45))
    # A run left open past midnight or into a holiday belongs to its latest trading date.
    while day > start:
        day -= timedelta(days=1)
        if config.is_trading_day(day):
            return day.isoformat(), True
    return None, False


_REVIEW_TIMEOUT = 420


def _review_near_open(config, ended):
    if not config.is_trading_day(ended.date()):
        return False
    hour, minute = config.MARKET_OPEN
    start = ended.replace(hour=hour, minute=minute, second=0, microsecond=0)
    return 0 < (start - ended).total_seconds() <= _REVIEW_TIMEOUT + 60


def scorecard_after_close(data_dir, run=None, day=None, partial_day=None):
    """23 Dec (docs/187): after a live session has stopped, write the day's scorecard (every account side by side,
    losers first, after charges) to data/conductor/scorecards/. Read-only on the journals; a failure here is only
    printed, it never changes how the session ended."""
    try:
        cmd = [sys.executable, "-B", "-m", "apex.conductor.scorecard", "--data", data_dir]
        if day:
            cmd.extend([day, "--after-close"])
        elif partial_day:
            cmd.extend([partial_day, "--interim"])
        r = (run or subprocess.run)(cmd, env=child_env("live", data_dir),
                                    creationflags=getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0),
                                    cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
                                    timeout=_REVIEW_TIMEOUT if day else 120)
        line = next((x for x in (r.stdout or "").splitlines() if x.strip() and not x.startswith("#")), "")
        print("scorecard: " + (line.strip() or f"not written (exit code {r.returncode})"), flush=True)
        if r.returncode:
            print("scorecard error: " + " | ".join((r.stderr or "").strip().splitlines()[-3:]), flush=True)
        print(f"scorecard folder: {os.path.join(data_dir, 'conductor', 'scorecards')}", flush=True)
        if day:
            # A successful backfill can be followed by today's failure. Report both.
            statuses = [s for s in (r.stdout or "").splitlines() if s.startswith("Progress review ")]
            print("\n".join(statuses) or f"Progress review unavailable (scorecard exit {r.returncode})", flush=True)
    except subprocess.TimeoutExpired:
        print("Session report timed out. Check the dated scorecard and Progress separately.", flush=True)
    except Exception as e:
        print(f"scorecard not written: {type(e).__name__} {e}", flush=True)


def port_busy(port):
    s = socket.socket()
    try:
        s.bind(("127.0.0.1", port))
        return False
    except OSError:
        return True
    finally:
        s.close()


# ── session ────────────────────────────────────────────────────────────────
def clock_error(run=subprocess.run):
    """24 Dec: seconds the laptop clock is slow (+) or fast (-) against Windows' own time server; None when it cannot
    be asked. After a restart that day the clock ran 1.9 s slow for the rest of the session."""
    try:
        r = run(["w32tm", "/stripchart", "/computer:time.windows.com", "/samples:1", "/dataonly"],
                capture_output=True, text=True, timeout=6)
        m = re.search(r",\s*([+-]\d+\.\d+)s", r.stdout or "")
        return float(m.group(1)) if m else None
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


def laptop_note(error=clock_error, battery=None, out=print):
    """Two warnings before a session. They never stop the start."""
    if battery is None:
        from apex.host_perf import on_battery as battery
    off, left = error(), battery()
    if off is None:
        out("  [NOTE] The laptop clock could not be checked (no answer from the time server).")
    elif abs(off) >= 1.0:
        out(f"  [WARN] THE LAPTOP CLOCK IS {abs(off):.1f} s {'SLOW' if off > 0 else 'FAST'}. Open Windows Settings, Time & language, "
            "Date & time, and press Sync now. A larger error can stop trades from filling.")
    else:
        out(f"  [PASS] Laptop clock (off by {abs(off):.1f} s)")
    if left is not None:
        out(f"  [WARN] THE LAPTOP IS ON BATTERY{f' ({left}% left)' if left >= 0 else ''}. Plug the charger in before the session.")


def config_gate(validate=None, env=None, out=print):
    """True when a live session may start. 15 Nov (review): config.validate() ran only in the optional `preflight`
    command, so `live` could start on a mistyped parameter or an unreadable pool file. `live` now runs it first and
    does not start on a problem. APEX_ALLOW_BAD_CONFIG=1 starts anyway; the problems are printed either way."""
    if validate is None:
        from apex import config
        def validate():
            problems = list(config.validate())
            if config.SUMMIT_LIVE_PARALLEL and not problems:
                summit_preflight(config.now_ist().date().isoformat())
            return problems
    env = os.environ if env is None else env
    try:
        probs = list(validate())
    except Exception as e:                       # the check itself failing is a problem, not a pass
        probs = [f"the configuration check failed: {type(e).__name__}: {e}"]
    if not probs:
        return True
    out("\n  CONFIGURATION PROBLEMS:")
    for p in probs:
        out(f"    - {p}")
    if env.get("APEX_ALLOW_BAD_CONFIG") == "1":
        out("  APEX_ALLOW_BAD_CONFIG=1 is set: starting anyway.\n")
        return True
    out("  Not starting. Fix the above, or set APEX_ALLOW_BAD_CONFIG=1 to start anyway.\n")
    return False


def session_value(text):
    """Accept the copied value or the broker's redirect. Never store a whole URL."""
    raw = text.strip()
    match = re.search(r"(?:^|[?&#])api_?session=([^&#\s]*)", raw, re.I)
    value = urllib.parse.unquote(match.group(1)) if match else raw
    if (not value or "://" in value or any(c.isspace() or c in "?#&" for c in value)
            or (not match and "=" in value.rstrip("="))):
        raise ValueError("Missing or invalid API session value. Saved credentials are unchanged.")
    return value


def cmd_session(profile):
    from apex import config
    from apex.feed_breeze import read_profile
    name = f"breeze_{profile}.json" if profile else "breeze.json"
    path = os.path.join(config.SECRETS_DIR, name)
    c = read_profile(path) if os.path.exists(path) else {}
    for key, label in (("api_key", "key"), ("api_secret", "secret")):
        if not isinstance(c.get(key), str) or not c[key].strip():
            c[key] = getpass.getpass(f"Breeze API {label} (hidden): ").strip()
            if not c[key]:
                raise SystemExit(f"Empty API {label}. Saved credentials are unchanged.")
    login = "https://api.icicidirect.com/apiuser/login?api_key=" + urllib.parse.quote_plus(c["api_key"])
    print("\nComplete the browser login, then copy the API_Session value from the address bar.")
    try:
        if not webbrowser.open(login):
            print("Browser could not open. Use the Breeze login page to obtain the session value.")
    except Exception:
        print("Browser could not open. Use the Breeze login page to obtain the session value.")
    try:
        c["session_token"] = session_value(getpass.getpass("\nSession token (hidden): "))
    except ValueError as exc:
        raise SystemExit(str(exc)) from None
    os.makedirs(config.SECRETS_DIR, exist_ok=True)
    from apex import fsutil
    fsutil.write_text(path, json.dumps(c), fsync=True)
    more = f" --profile {profile}" if profile else ""
    next_step = (r"run .\ApexOptions.cmd start (it checks first, then starts)"
                 if os.environ.get("APEX_WINDOWS_LAUNCHER") == "1" and not profile
                 else f"run py -3.13 run_apex.py preflight{more} (the start-up check), then py -3.13 run_apex.py live{more}")
    print(f"Saved to {path}. Keep the session local.\n"
          "  If ApexOptions is already open and waiting for a new token: nothing more to do, it reconnects by itself "
          f"within about 10 seconds.\n  If it is not started yet: {next_step}")


# ── preflight ──────────────────────────────────────────────────────────────
# C-32: the key may be quoted (JSON: "api_key": "..."), the value may be unquoted (.env) and
# may contain / = . (base64-ish); PLACEHOLDER is tested on the VALUE only.
KEYLIKE = re.compile(r"""(?i)["']?(api_?key|api_?secret|session_?token)["']?\s*[:=]\s*["']?([^\s"',]{8,})""")
# obvious stand-ins quoted in docs/research notes (e.g. api_key="sk-no-key-required") are not leaks
PLACEHOLDER = re.compile(r"no-?key|your[_-]?|xxx|example|placeholder|dummy|change ?me|sample|redacted|<[^>]*>|\.\.\.", re.I)
SCAN_SKIP = {"secrets", "data", "logs", ".git", "__pycache__"}
# exact (file, value) pairs known to be test vectors, not credentials: the council report
# quotes the scanner's own test string. Anything else in that file is still reported.
# 14 Dec: the third-party skill library's sample code reads a key from the environment; it holds no key.
SCAN_ALLOW = {("docs/07_COUNCIL_REPORT.md", "abc/def=ghi.jkl"),
              ("agent-skills/skills/security-and-hardening/references/hardening-patterns.md", "process.env.STRIPE_API_KEY;")}
SCAN_EXT = (".py", ".md", ".json", ".js", ".html", ".txt", ".cfg", ".ini",
            ".yml", ".yaml", ".toml", ".env", ".ps1", ".bat", ".csv", ".ipynb")
# said before the look, so that a start which is reading files does not seem to hang (25 Dec)
SCAN_NOTICE = "  looking through the project's text files for stray credentials, this can take a minute or two ..."


# 25 Dec: the pattern alone reads about 1 MB a second on the throttled laptop and the project
# holds 1 GB of text, so the start stood still 11 to 13 minutes. Every match holds one of these
# six words, so only the places where one stands are tried. Same answers, in the same order.
KEYWORDS = ("api_key", "apikey", "api_secret", "apisecret", "session_token", "sessiontoken")
# the case-blind pattern also takes these four letters for i, s and k: such a text goes the plain way
KEY_ODD = ("\u0130", "\u0131", "\u017f", "\u212a")


def credential_hits(text):
    """The values in text that look like a real credential (not a doc stand-in)."""
    low = text.lower()
    if len(low) != len(text) or any(c in text for c in KEY_ODD):
        return [m.group(2) for m in KEYLIKE.finditer(text) if not PLACEHOLDER.search(m.group(2))]
    at = set()
    for word in KEYWORDS:
        i = low.find(word)
        while i >= 0:
            at.add(i)
            i = low.find(word, i + 1)
    out, end = [], 0
    for i in sorted(at):
        if i < end:                 # inside the match before: the pattern never starts a match there
            continue
        m = KEYLIKE.match(text, i)
        if m:
            end = m.end()
            if not PLACEHOLDER.search(m.group(2)):
                out.append(m.group(2))
    return out


def scan_credentials(root=ROOT):
    """Files under root (relative paths) holding credential-shaped strings. Only the
    TOP-LEVEL folder of each path decides a skip (C-75): a checkout under ...\\data\\...
    is still scanned, and .github is not mistaken for .git."""
    leaks = []
    for dp, dn, fn in os.walk(root):
        rel = os.path.relpath(dp, root)
        if rel != "." and rel.split(os.sep)[0] in SCAN_SKIP:
            dn[:] = []
            continue
        # A local virtual environment contains third-party credential examples
        # (Breeze, FastAPI). Only prune installed packages, not .env or project files.
        parts = rel.split(os.sep)
        if (parts[0] in (".venv", "venv") and
                (parts[1:] == ["Lib"] or
                 (len(parts) == 3 and parts[1] == "lib" and parts[2].startswith("python"))) and
                "site-packages" in dn and os.path.isfile(os.path.join(root, parts[0], "pyvenv.cfg"))):
            dn.remove("site-packages")
        for f in fn:
            if f.endswith(SCAN_EXT) or f == ".env" or f.startswith(".env."):
                try:
                    with open(os.path.join(dp, f), encoding="utf-8", errors="ignore") as fh:
                        relf = os.path.normpath(os.path.join(rel, f)).replace(os.sep, "/")
                        if any((relf, v) not in SCAN_ALLOW for v in credential_hits(fh.read())):
                            leaks.append(relf)
                except Exception:
                    pass
    return leaks


def gitignore_ok(root=ROOT):
    """secrets/, data/ and logs/ are all ignored: `git check-ignore` when git is there,
    otherwise a look at .gitignore."""
    try:
        r = [subprocess.run(["git", "-C", root, "check-ignore", "-q", p], capture_output=True,
                            timeout=10).returncode for p in ("secrets/x", "data/x", "logs/x")]
        if all(c in (0, 1) for c in r):          # 128 = not a repository / git error -> fall back
            return all(c == 0 for c in r)
    except Exception:
        pass
    gi = os.path.join(root, ".gitignore")
    try:
        text = open(gi, encoding="utf-8").read()
    except Exception:
        return False
    lines = {ln.strip().strip("/") for ln in text.splitlines()}
    return {"secrets", "data", "logs"} <= lines


def gitignore_note(root=ROOT):
    """16 Nov (owner: "Yes, after close"): the preflight line about .gitignore, as a NOTE. secrets/ and data/ are kept
    in git by the owner's standing choice, so the old check (all three folders ignored) failed every morning and
    turned a clean preflight into NO-GO. The line now reports and never decides."""
    try:
        r = subprocess.run(["git", "-C", root, "check-ignore", "-q", "logs/x"], capture_output=True, timeout=10).returncode
        logs = "yes" if r == 0 else ("no" if r == 1 else "unknown")
    except Exception:
        logs = "unknown"
    return f"secrets/ and data/ are kept in git (the owner's choice); logs/ ignored: {logs}"


def saved_champion(config, learning):
    """The champion in the learning file, read only. 24 Dec: a missing or unreadable file stopped the live start here,
    although the engine itself recovers from it (learning.load_state puts the owner's account back and keeps the bad
    file). The check now goes on with the account the engine will use, and says so."""
    try:
        with open(learning.STATE, encoding="utf-8-sig") as stream:
            return json.load(stream)["champion"]
    except (OSError, ValueError, KeyError, TypeError) as e:
        owner = (getattr(config, "CHAMPION_OWNER", None) or (config.CHAMPION_DEFAULT,))[0]
        print(f"  [WARN] The learning file {learning.STATE} could not be read ({type(e).__name__}). The engine starts "
              f"with the owner's account, {owner}.")
        return owner


def summit_preflight_shape(day):
    """Build the day's accounts and check their shape only: no saved books, no model history (they belong to the
    day the engine actually starts on)."""
    from apex import config
    from apex.engine import conductor, learning, summit_readiness
    champion = saved_champion(config, learning)
    order = list(config.VARIANTS)
    lead = conductor.live_conductor(day, order)
    parallel = {name: conductor.comparison_conductor(day, order, name, config.VARIANTS[name])
                for name in config.live_books(day)[1:]}
    summit_readiness.check_accounts(champion, order, lead, parallel)


def summit_preflight(day):
    """Construct the live policies without opening the engine, journals or a feed."""
    from apex import config
    from apex.engine import conductor, learning, summit_odds
    from apex.engine import paper, summit_readiness
    champion = saved_champion(config, learning)
    order = list(config.VARIANTS)
    lead = conductor.live_conductor(day, order)
    # 23 Dec: from config.PAIR_FROM the required accounts are the pair, its four shadows and the three trial accounts
    parallel = {name: conductor.comparison_conductor(day, order, name, config.VARIANTS[name])
                for name in config.live_books(day)[1:]}
    summit_readiness.check_accounts(champion, order, lead, parallel)
    summit_readiness.check_restored(day, paper.load_books(day, strict=True), (m["book"] for m in lead.members))
    model = summit_odds.load()
    if model["last"] >= day:
        raise ValueError("Net probability history overlaps this session")
    for src in summit_odds.SOURCES:
        summit_odds.predict(model["weights"], src, 60, 0., False)
        if not model["books"][src]["n"]:
            raise ValueError("Missing source history")


DASHBOARD_ASSETS = {
    "evolution.js", "evolution.css",
    "app.js", "style.css", "held.js", "twins.css", "dashboard-health.js", "insights.css", "insights.js",
    "insight-model.js", "insight-flows.js", "insight-levels.js", "insight-stocks.js", "insight-extremes.js",
    "sr-history.js", "sr-view.js", "sr-view.css", "sr-paper-view.js", "sr-paper.css", "quotes.css", "trade-history.css", "record-strip.js",
    "session-panel.js", "session-panel.css",
    # 25 Dec 2026: one screen, one score (docs/188)
    "book-names.js", "panel-state.js", "panel-state.css", "live-card.js", "live-card.css", "side-view.js", "trade-support.js", "side-support.css", "score-trail.js", "score-trail.css",
    "folds.js", "commentary.js", "voice.js", "panels.js",
}


def missing_dashboard_files(folder):
    """Verify actual local links, even when an error handler removes a failed asset."""
    from html.parser import HTMLParser
    referenced = set()

    class Assets(HTMLParser):
        def handle_starttag(self, tag, attrs):
            attrs = dict(attrs)
            if tag not in ("script", "link"):
                return
            url = attrs.get("src" if tag == "script" else "href") or ""
            parts = urllib.parse.urlsplit(url)
            if not parts.netloc and not parts.scheme and parts.path.startswith("/static/"):
                referenced.add(parts.path[8:])

    parser = Assets()
    with open(os.path.join(folder, "index.html"), encoding="utf-8") as page:
        parser.feed(page.read())
    parser.close()
    missing = {"/static/" + name for name in DASHBOARD_ASSETS - referenced}
    # The Node observer alone loads the pricing and paper-account code.
    for name in referenced | {"insight-research.js", "sr-paper.js", "sr-level-books.js", "premium-lab.js",
                              "discovery234.js", "execution234.js", "forward234.js"}:
        path = os.path.join(folder, name)
        if not os.path.isfile(path) or not os.path.getsize(path):
            missing.add("/static/" + name)
    return sorted(missing)


def dashboard_check(config, *, runtime=True):
    """Separate UI readiness from trading configuration. Never open a feed."""
    issues = []
    try:
        missing = missing_dashboard_files(config.STATIC_DIR)
        if missing:
            issues.append("missing, empty or unlinked dashboard files " + ", ".join(missing))
    except Exception as exc:
        issues.append("dashboard files could not be verified (" + type(exc).__name__ + ")")
    try:
        from apex.breadth_live import roster
        if len(roster()) != 50:
            issues.append("Nifty roster incomplete")
    except Exception as exc:
        issues.append("Nifty roster unavailable (" + type(exc).__name__ + ")")
    if runtime:
        try:
            from apex.evidence_recorder import Recorder
            node, reason = Recorder.runtime()
            if not node:
                issues.append(reason + ". Session journal unavailable")
        except Exception as exc:
            issues.append("Session observer unavailable (" + type(exc).__name__ + ")")
    return issues


def cmd_preflight(profile, *, offline=False):
    from importlib.util import find_spec
    from apex import config
    res = []

    def check(name, ok, note=""):
        res.append(ok)
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}{(' — ' + note) if note else ''}")

    print("ApexOptions installation check (offline)\n" if offline else "ApexOptions preflight (paper mode)\n")
    ui_issues = dashboard_check(config)
    if offline:
        check("dashboard files, Nifty 50 roster and session observer", not ui_issues, " / ".join(ui_issues))
    elif ui_issues:
        print("  [WARN] DASHBOARD DEGRADED — " + " / ".join(ui_issues))
    else:
        print("  [PASS] Dashboard assets, Nifty 50 roster and Node.js. Live delivery still unverified.")
    if not offline:
        laptop_note()
    probs = config.validate()
    check("configuration self-check", not probs, "; ".join(probs) if probs else "")
    if os.name == "nt":
        try:
            import psutil
            psutil.Process().nice()  # read only, no priority change during preflight
            check("Windows process priority support", True)
        except Exception as exc:
            if offline:
                check("Windows process priority support", False, type(exc).__name__)
            else:
                print("  [WARN] Windows priority checks unavailable. Check the psutil installation.")
    shadow_on = os.environ.get("APEX_SHADOW24", "").strip() == "1"
    if os.name == "nt" and os.environ.get("APEX_THREAD_BOOST", "").strip() == "1":
        print("  [NOTE] Thread boost requested for engine and WebSocket reader. Verify both in the startup logs.")
    if not shadow_on and not offline:
        print("  [NOTE] Shadow 24 comparison is off. Setting APEX_SHADOW24=1 before the start turns it on for a session.")
    else:
        try:
            from research.audits.doc210 import live_worker, live_session, display
            if sys.version_info < (3, 13) or len(live_session.PROFILES) != 24:
                raise RuntimeError("Requires Python 3.13+ and 24 profiles")
            if set(live_session.PROFILES).difference(config.VARIANTS) or not config.FILL_NEXT_PRINT:
                raise RuntimeError("Missing original book definitions or next-print mode")
            if not os.path.getsize(os.path.join(config.STATIC_DIR, "shadow24.js")):
                raise RuntimeError("Missing comparison refresh script")
            print("  [PASS] Shadow 24 paper comparison modules available. "
                  + ("Check /shadow-24 after launch." if shadow_on else "Off unless APEX_SHADOW24=1 is set."))
        except Exception as exc:
            # An unavailable comparison must never block the primary trading process.
            if offline:
                check("Shadow 24 comparison installation", False, str(exc))
            else:
                print(f"  [WARN] Shadow 24 comparison unavailable: {exc}")
    # wsproto: the gateway's websocket backend (uvicorn ws="wsproto"); truststore: Windows-store
    # TLS trust for the live stream.  Both are in requirements.txt; a missing one is a real FAIL
    # (an earlier version printed PASS for a missing truststore, which hid the problem).
    for mod in ("numpy", "scipy", "pandas", "sklearn", "joblib", "fastapi", "uvicorn", "wsproto",
                "breeze_connect", "truststore", "websocket", "socketio", "engineio"):
        try:
            if mod == "breeze_connect":
                # SDK 1.0.69 downloads SecurityMaster.zip on import. Never do that
                # offline or before Truststore and the socket timeout are in place.
                check("Breeze SDK installed", find_spec(mod) is not None)
            else:
                __import__(mod)
                check(f"python package {mod}", True)
        except Exception as e:
            check(f"python package {mod}", False, f"{type(e).__name__} — reinstall from requirements.txt")
    now = config.now_ist()
    if config.SUMMIT_LIVE_PARALLEL:
        today = now.date().isoformat()
        pair = config.pair_on(today)             # 23 Dec: the live account is the pair from config.PAIR_FROM
        label = ("pair account, its comparison accounts, next-print fills and net probability model" if pair
                 else "four Summit paper accounts, next-print fills and net probability model")
        try:
            summit_preflight(today)
            check(label, True, "lead = Pullback first, Opening range second, no refusals" if pair
                  else "lead = Advanced Entry + Exits + Pressure")
        except Exception as e:
            check(label, False, f"{type(e).__name__} {e}")
        if not pair:
            # the shape the account takes on its first pair day, built now, so a fault shows the evening before
            try:
                summit_preflight_shape(config.PAIR_FROM)
                check(f"pair account from {config.PAIR_FROM}", True, "Pullback first, Opening range second; with its comparison accounts")
            except Exception as e:
                check(f"pair account from {config.PAIR_FROM}", False, f"{type(e).__name__} {e}")
    else:
        print("  [NOTE] Four-account mode is off. Check APEX_SUMMIT_* overrides.")
    if offline:
        # Import the real process entry points. Their main() functions are never called here.
        for mod in ("apex.feed_breeze", "apex.engine_main", "apex.gateway", "apex.breadth_live",
                    "apex.forecast_lab.live", "apex.engine.indworker", "pygame"):
            try:
                __import__(mod)
                check(mod, True)
            except Exception as e:
                check(mod, False, f"{type(e).__name__} — check the installation")
        if not config.SUMMIT_LIVE_PARALLEL:
            check("default four-account setup", False, "check APEX_SUMMIT_* overrides")
        check("paper trading only", config.PAPER_ONLY)
        # Asset, roster and observer checks above are shared with online preflight.
        print(SCAN_NOTICE, flush=True)
        leaks = scan_credentials(ROOT)
        check("no credential-shaped strings outside secrets/", not leaks, ", ".join(leaks))
        ok = all(res)
        print("\n  " + ("Installation OK" if ok else "Installation check failed") +
              ". Offline only. Run preflight before using live data.")
        return ok
    warning = calendar_warning(config, now)
    if warning:
        print(f"  {warning}")
    else:
        check("NSE holiday calendar covers today .. the farthest expiry", True)
    trading = config.is_trading_day(now.date())
    check("today is a trading day (for live)", trading,
          "" if trading else f"{now.date()} is an NSE holiday / not a trading day — live would get no market data")
    w = config.weekly_expiries(now, 2)
    check("weekly expiries", len(w) == 2, f"{w[0]} and {w[1]}" if len(w) == 2 else "")
    print(SCAN_NOTICE, flush=True)
    leaks = scan_credentials(ROOT)
    check("no credential-shaped strings outside secrets/", not leaks, ", ".join(leaks))
    print(f"  [NOTE] {gitignore_note(ROOT)}")       # 16 Nov: a note, no longer a GO / NO-GO line (gitignore_note)
    check(f"port {config.PORT} free", not port_busy(config.PORT))
    trust = "n/a"
    try:
        from apex.feed_breeze import install_trust
        trust = install_trust()
    except Exception as e:
        trust = str(e)
    # (the fallback text mentions 'truststore' too — test the prefix, not a substring)
    check("TLS trust", trust.startswith("truststore"), trust)
    for host in ("api.icicidirect.com", "livestream.icicidirect.com"):
        try:
            import ssl
            ctx = ssl.create_default_context()
            with socket.create_connection((host, 443), timeout=6) as s:
                with ctx.wrap_socket(s, server_hostname=host):
                    pass
            check(f"TLS handshake {host}", True)
        except Exception as e:
            check(f"TLS handshake {host}", False, str(e)[:120])
    try:
        from apex.feed_breeze import load_credentials
        c = load_credentials(profile)
        check("credentials file", True, "secrets/" + (f"breeze_{profile}.json" if profile else "breeze.json"))
        br = None
        sdk_loaded = False
        previous_timeout = socket.getdefaulttimeout()
        try:
            socket.setdefaulttimeout(60)
            from apex import breeze_sdk
            breeze_sdk.ready(print)
            from breeze_connect import BreezeConnect
            sdk_loaded = True
            br = BreezeConnect(api_key=c["api_key"])
            # paper-only interlock (C-33): order-like methods raise, and only data endpoints
            # (customerdetails, SecurityMaster.zip, quotes, optionchain, ...) may be requested
            from apex import interlock
            interlock.install(br)
            if not interlock.patch_requests(timeout=15):
                raise RuntimeError("Could not install the paper-only request guard")
            br.generate_session(api_secret=c["api_secret"], session_token=c["session_token"])
            check("Breeze session valid today", True)
        except Exception as e:
            br = None   # An SDK instance can exist even though generate_session failed.
            reason = str(e).lower()
            if "session key is expired" in reason or "could not authenticate" in reason:
                note = ("Expired session key" if "expired" in reason else "Authentication refused")
                if os.environ.get("APEX_WINDOWS_LAUNCHER") == "1" and not profile:
                    note += r" — run .\ApexOptions.cmd session"
                else:
                    note += " — run py -3.13 run_apex.py session" + (f" --profile {profile}" if profile else "")
            else:
                note = f"{type(e).__name__} during Breeze login. Verify connectivity and the security master."
            check("Breeze session valid today", False, note)
            print("  [SKIP] Quotes, instrument tokens and stream authentication require a valid Breeze session.")
        finally:
            socket.setdefaulttimeout(previous_timeout)
        if br is not None:
            # the contracts the feed must resolve offline (the SDK returns '4.1!False' for unknown ones)
            br.interval = ""
            w0 = config.weekly_expiries(now, 1)[0]
            mexp = config.monthly_expiry(now)
            probes = [("NIFTY index", dict(exchange_code="NSE", stock_code="NIFTY")),
                      ("NIFTY futures " + config.ws_expiry(mexp), dict(exchange_code="NFO", stock_code="NIFTY", product_type="futures", expiry_date=config.ws_expiry(mexp))),
                      ("HDFC Bank cash (HDFBAN)", dict(exchange_code="NSE", stock_code="HDFBAN"))]
            spot = 0.0
            try:
                r = br.get_quotes(stock_code="NIFTY", exchange_code="NSE", product_type="cash", expiry_date="", right="", strike_price="")
                rows = (r or {}).get("Success") or []
                spot = float(rows[0].get("ltp") or 0) or float(rows[0].get("previous_close") or 0) if rows else 0.0
            except Exception:
                pass
            check("NIFTY quote by REST", spot > 0, f"{spot:.1f}" if spot else "no ltp/previous_close in response")
            if spot > 0:
                atm = round(spot / config.STRIKE_STEP) * config.STRIKE_STEP
                for suffix, side in (("CE", "call"), ("PE", "put")):
                    probes.append((f"NIFTY {int(atm)} {suffix} {config.ws_expiry(w0)}",
                                   dict(exchange_code="NFO", stock_code="NIFTY", product_type="options",
                                        expiry_date=config.ws_expiry(w0), strike_price=str(int(atm)), right=side)))
            for name, kw in probes:
                try:
                    r = br.get_stock_token_value(get_exchange_quotes=True, get_market_depth=False, **kw)
                    ok = isinstance(r, tuple) and r[0] and "False" not in str(r[0])
                    check(f"token: {name}", bool(ok), str(r[0]) if ok else f"not in the security master ({str(r)[:60]})")
                except Exception as e:
                    check(f"token: {name}", False, str(e)[:80])
        # The SDK's ws_connect() reports every failure as 'Failed to connect to live stream'.
        # Do the same handshake in two visible steps instead, keeping the real error text.
        from apex.feed_breeze import connect_stream, drop_stream, stream_hint, stream_probe, stream_versions
        try:
            check("stream libraries", True, stream_versions())
        except Exception as e:
            check("stream libraries", False, str(e)[:120])
        proxies = sorted(k for k in os.environ if k.lower() in ("https_proxy", "http_proxy", "all_proxy", "wss_proxy"))
        if proxies:
            print(f"         note: proxy variables set ({', '.join(proxies)}) — the websocket goes through that proxy too")
        ok = False
        if sdk_loaded:
            try:
                ok, det = stream_probe()
            except Exception as e:
                ok, det = False, f"{type(e).__name__}: {str(e)[:140]}"
            hint = stream_hint(det) if not ok else ""
            check("livestream engine.io handshake (raw websocket)", ok, det + (f" → {hint}" if hint else ""))
        else:
            print("  [SKIP] Stream probe requires the Breeze SDK and its instrument download.")
        if ok and br is not None:
            try:
                connect_stream(br)
                check("websocket connect + auth (livestream)", True)
            except Exception as e:
                det = str(e)[:160]
                hint = stream_hint(det)
                check("websocket connect + auth (livestream)", False, det + (f" → {hint}" if hint else ""))
            finally:
                drop_stream(br)
        elif br is not None:
            print("  [SKIP] Stream authentication needs a successful raw handshake.")
    except SystemExit as e:
        check("credentials file", False, str(e))
    ok = all(res)
    go = ("GO — preflight passed" if os.environ.get("APEX_WINDOWS_LAUNCHER") == "1" and not profile
          else "GO — start with:  py -3.13 run_apex.py live" + (f" --profile {profile}" if profile else ""))
    if ok and ui_issues:
        go = "Paper feed checks passed. DASHBOARD DEGRADED — see warnings above"
    if ok and not config.SUMMIT_LIVE_PARALLEL:
        go += " · Four-account mode OFF"
    print("\n  " + (go if ok else "NO-GO — fix the FAIL lines above"))
    return ok


def _mode_dir(mode, data_dir):
    if data_dir:
        return os.path.abspath(data_dir)
    if mode == "sim":
        return latest_sim_dir() or data_dir_for("sim")
    return data_dir_for(mode)


def cmd_learn(mode, force=False, data_dir=None):
    os.environ["APEX_DATA"] = _mode_dir(mode, data_dir)
    from apex import config
    from apex.engine import learning
    day = config.now_ist().date().isoformat()
    if learning.already_learned(day) and not force:
        print(f"{day} was already learned; the report is below. Use --force to re-run (streaks and "
              f"promotions move only once per evening either way).")
        print(open(learning.REPORT, encoding="utf-8").read())
        return learning.load_state()
    s = learning.learn(day)
    print(open(learning.REPORT, encoding="utf-8").read())
    return s


def cmd_report(mode, data_dir=None):
    os.environ["APEX_DATA"] = _mode_dir(mode, data_dir)
    from apex import config
    from apex.engine import learning
    paper = os.path.join(config.DATA_DIR, "paper")
    files = sorted(f for f in os.listdir(paper) if f.startswith("trades_")) if os.path.isdir(paper) else []
    if files:
        print(f"== {files[-1]} ==")
        print(open(os.path.join(paper, files[-1]), encoding="utf-8").read())
    if os.path.exists(learning.REPORT):
        print(open(learning.REPORT, encoding="utf-8").read())


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="ApexOptions (paper trading)")
    ap.add_argument("cmd", choices=["live", "sim", "replay", "acceptance", "session", "check", "preflight", "learn", "report"])
    ap.add_argument("file", nargs="?")
    ap.add_argument("--profile", default="", help="second Breeze account: secrets/breeze_<profile>.json")
    ap.add_argument("--speed", type=float, default=10.0)
    ap.add_argument("--fast", action="store_true", help="replay: single-process lock-step replay (T02), same books, 5-10x faster")
    ap.add_argument("--days", type=int, default=1)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--record", action="store_true")
    ap.add_argument("--gap", default="", help="sim drill: feed outage START_SOD,SECONDS,JUMP_PTS (e.g. 37800,40,30)")
    ap.add_argument("--continue", dest="resume", action="store_true",
                    help="sim: resume the most recent sim run (its capital and books) instead of a fresh one")
    ap.add_argument("--force", action="store_true", help="learn: re-run even if today was already learned")
    ap.add_argument("--mode", default="live", help="for learn/report: live | sim | replay")
    ap.add_argument("--dir", default="", help="for learn/report: a run folder, e.g. data/replay/<day>/<stamp>")
    ap.add_argument("--no-browser", action="store_true")
    ap.add_argument("--no-helpers", action="store_true", help="live: do not start the Forecast Lab with the system "
                    "(APEX_HELPERS=0 does the same)")
    ap.add_argument("--helpers", action="store_true", help="sim / replay: start the helpers too (off by default there)")
    ap.add_argument("--stay-open", action="store_true", help="live: do not stop by itself after the close "
                    "(APEX_AUTO_CLOSE=0 does the same)")
    ap.add_argument("--port", type=int, default=0, help="dashboard port (default 8780); each port gets its own "
                    "shared memory, so several replays/sims can run with dashboards at once")
    a = ap.parse_args()
    if a.cmd in ("live", "preflight", "check"):
        live_policy_defaults(os.environ)
        # Validate exactly the directory that child_env("live") gives the engine.
        os.environ["APEX_DATA"] = data_dir_for("live")
    if a.port:
        os.environ["APEX_PORT"] = str(a.port)       # read by apex.config here and in every child process
    helpers = False if a.no_helpers else (True if a.helpers else None)      # 13 Dec: apex/companions.py
    if a.cmd == "session":
        cmd_session(a.profile)
    elif a.cmd in ("preflight", "check"):
        sys.exit(0 if cmd_preflight(a.profile, offline=a.cmd == "check") else 1)
    elif a.cmd == "learn":
        if a.dir and not os.path.isdir(a.dir):
            sys.exit(f"--dir {a.dir}: no such folder")
        cmd_learn(a.mode, a.force, a.dir or None)
    elif a.cmd == "report":
        if a.dir and not os.path.isdir(a.dir):
            sys.exit(f"--dir {a.dir}: no such folder")
        cmd_report(a.mode, a.dir or None)
    elif a.cmd == "live":
        if not live_policy_gate(os.environ):     # 23 Dec (docs/179 F-17): no silent change of the live account
            sys.exit(2)
        if not config_gate():                    # 15 Nov: the self-check at every live start, not only in preflight
            sys.exit(2)
        from apex import config
        issues = dashboard_check(config, runtime=False)
        if issues:
            print("  [WARN] DASHBOARD DEGRADED — " + " / ".join(issues))
        laptop_note()
        print("  [NOTE] Live launch checks configuration. Confirm active feed, observer and page status on LIVE.")
        supervise("live", [a.profile] if a.profile else [], 1.0, not a.no_browser, helpers=helpers, stay_open=a.stay_open)
    elif a.cmd == "sim":
        args = ["--speed", str(a.speed), "--days", str(a.days), "--seed", str(a.seed)] + (["--record"] if a.record else [])
        if a.gap:
            args += ["--gap", a.gap]
        supervise("sim", args, a.speed, not a.no_browser, data_dir=sim_run_dir(resume=a.resume), helpers=helpers)
    elif a.cmd == "acceptance":
        # D-119 (council 4, m27): replay a recorded day lock-step, then the behaviour checks of apex/acceptance.py
        if not a.file or not os.path.exists(a.file):
            sys.exit("acceptance needs a recorded file, e.g. data/ticks/2026-10-19.jsonl.gz")
        run_dir = replay_run_dir(a.file)
        if a.fast:                                   # council 5 T02: the single-process replay, same books, ~3x faster
            os.environ["APEX_DATA"] = run_dir
            os.environ["APEX_FAST"] = "1"
            print(f"  replay run folder: {run_dir}  (fast, single process)", flush=True)
            sys.argv = ["apex.replay_fast", os.path.abspath(a.file)]
            from apex import replay_fast
            replay_fast.main()
        else:
            supervise("replay", [os.path.abspath(a.file), "--speed", "1000"], 1000.0, False, data_dir=run_dir, helpers=False)
        from apex import acceptance
        fails, notes = acceptance.check_run(run_dir)
        print("\n".join(notes))
        print("\nACCEPTANCE: " + ("FAIL" if fails else "PASS (behaviour only — not a profit claim)"))
        for f in fails:
            print("  - " + f)
        sys.exit(1 if fails else 0)
    elif a.cmd == "replay" and a.fast:
        # T02 (council 5): feed + engine in one process, same lock-step boundaries, identical books, 5-10x faster
        if not a.file:
            sys.exit("replay needs a recorded file, e.g. data/ticks/2026-10-19.jsonl.gz")
        run_dir = replay_run_dir(a.file)
        os.environ["APEX_DATA"] = run_dir
        os.environ["APEX_FAST"] = "1"
        # 15 Dec: a direct replay starts in an empty folder, so it had no previous day's high / low / close and a trade
        # that books at such a level (27 Oct, Opening range at PDH) ran on instead. Read them from the live record
        # (daystate.load_prior uses only days before the replayed day). Set APEX_PRIOR_LEVELS yourself to override.
        _lv = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "learning", "day_levels.json")
        if not os.environ.get("APEX_PRIOR_LEVELS") and os.path.exists(_lv):
            os.environ["APEX_PRIOR_LEVELS"] = _lv
        print(f"  previous-day levels from: {os.environ.get('APEX_PRIOR_LEVELS') or 'NONE (no level exits or level checks)'}", flush=True)
        print(f"  replay run folder: {run_dir}  (fast, single process{', dashboard on' if not a.no_browser else ''})", flush=True)
        sys.argv = ["apex.replay_fast", os.path.abspath(a.file)] + ([] if a.no_browser else ["--gateway"])
        from apex import replay_fast
        replay_fast.main()
    elif a.cmd == "replay":
        if not a.file or not os.path.exists(a.file):
            sys.exit("replay needs a recorded file, e.g. data/ticks/2026-10-19.jsonl.gz")
        supervise("replay", [os.path.abspath(a.file), "--speed", str(a.speed)], a.speed, not a.no_browser,
                  data_dir=replay_run_dir(a.file), helpers=helpers)


if __name__ == "__main__":
    main()
