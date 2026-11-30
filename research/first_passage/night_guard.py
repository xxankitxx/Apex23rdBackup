"""29 Nov: keeps the overnight replay (night_replay.py) inside the owner's rules and sees it through to the end.

    py -3.13 research/first_passage/night_guard.py <pid of the running driver>

1. No heavy job between 08:45 and 15:35 on a weekday (the live engine trades 09:15-15:30). If a driver is still
   running at 08:45 it is stopped with its replays, the unfinished run folders are removed (a half-run tape is never
   kept), and the driver is started again at 15:35. Finished tapes are never touched.
2. When all 27 tapes are finished, the four that ran first under older code (commit 636a777, version-1 reach cards) are
   set aside as today28_v1_<day> and run again under the code of the other 23 (owner, 28 Nov: "Yes, re-run them").
3. Ends with a line "rerun finished ..." in data/replay/batch/today28_driver.log, saying whether everything is done.

It replaces night_rerun4.py. It starts nothing in the trading window and gives up, saying so, after three restarts."""
import datetime
import json
import os
import shutil
import subprocess
import sys
import time

ROOT = r"D:\ApexOptions"
HERE = os.path.join(ROOT, "research", "first_passage")
sys.path.insert(0, HERE)
import night_replay as NR                      # noqa: E402  (its main is guarded; importing starts nothing)

BATCH, LOG = NR.BATCH, NR.LOG
FIRST4 = ("2026-11-27", "2026-11-26", "2026-10-19", "2026-10-21")
OLD_CODE = "7bd9a8cd3500"                      # source hash of the four early runs
MAX_STARTS = 3


def log(msg):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + "guard: " + msg + "\n")


def in_window(now=None):
    now = now or datetime.datetime.now()
    return now.weekday() < 5 and datetime.time(8, 45) <= now.time() < datetime.time(15, 35)


def alive(pid):
    out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True).stdout
    return f" {pid} " in out


def manifest(day):
    try:
        with open(os.path.join(BATCH, f"{NR.PREFIX}_{day}", "manifest.json"), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def unfinished(days):
    return [d for d in days if manifest(d).get("status") != "ok"]


def clear_unfinished(days):
    """Remove run folders that exist but are not finished, so the driver runs those tapes again from the start."""
    gone = []
    for d in unfinished(days):
        run = os.path.join(BATCH, f"{NR.PREFIX}_{d}")
        if os.path.isdir(run):
            for _ in range(6):
                shutil.rmtree(run, ignore_errors=True)
                if not os.path.exists(run):
                    break
                time.sleep(5)
            try:
                os.remove(run + ".driver.out")
            except OSError:
                pass
            gone.append(d + ("" if not os.path.exists(run) else " (COULD NOT REMOVE)"))
    return gone


def stop_tree(pid):
    subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True, text=True)
    time.sleep(10)


def start_driver():
    return subprocess.Popen([sys.executable, os.path.join(HERE, "night_replay.py"), "--go"], cwd=ROOT).pid


def see_through(pid, days, label):
    """Watch one driver to its end, pausing for the trading window. True when every tape of `days` is finished."""
    starts = 0
    while True:
        while pid is not None and alive(pid):
            if in_window():
                stop_tree(pid)
                log(f"{label}: 08:45 on a trading day - driver {pid} and its replays stopped; removed unfinished runs: "
                    f"{' '.join(clear_unfinished(days)) or 'none'}; resuming at 15:35")
                pid = None
                break
            time.sleep(60)
        time.sleep(20)
        left = unfinished(days)
        if not left:
            return True
        while in_window():
            time.sleep(60)
        if starts >= MAX_STARTS:
            log(f"{label}: gave up after {MAX_STARTS} restarts; NOT finished: {' '.join(left)}")
            return False
        starts += 1
        log(f"{label}: {len(left)} tapes not finished ({' '.join(left)}); removed half-run folders: "
            f"{' '.join(clear_unfinished(days)) or 'none'}; starting the driver (start {starts} of {MAX_STARTS})")
        pid = start_driver()


if __name__ == "__main__":
    first = int(sys.argv[1])
    try:                                                # keep Windows from idle-sleeping while this process lives
        import ctypes
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)
    except Exception:
        pass
    days = NR.tapes()
    log(f"watching driver {first}; {len(days)} tapes, {len(unfinished(days))} not finished yet; no replay runs "
        f"08:45-15:35 on weekdays; then the four early tapes are run again")
    ok = see_through(first, days, "main run")
    if ok:
        old = [d for d in FIRST4 if manifest(d).get("source_hash") == OLD_CODE]
        while in_window():
            time.sleep(60)
        for d in old:
            for name in (f"{NR.PREFIX}_{d}", f"{NR.PREFIX}_{d}.driver.out"):
                src, dst = os.path.join(BATCH, name), os.path.join(BATCH, name.replace(NR.PREFIX + "_", NR.PREFIX + "_v1_", 1))
                if os.path.exists(src) and not os.path.exists(dst):
                    os.rename(src, dst)
        log(f"main run complete; older runs set aside as today28_v1_<day>: {' '.join(old) or 'none'}; running them again")
        ok = see_through(None, days, "re-run")
    left = unfinished(days)
    log("rerun finished: " + ("every tape finished under one code version" if ok and not left
                              else f"NOT done, unfinished: {' '.join(left)}"))
