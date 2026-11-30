"""28 Nov night (owner: "Run it tonight"): the full engine, today's code and today's account rule, on every tape.

One run folder per tape, data/replay/batch/today28_<day>/ (apex.replay_batch: private shared memory, its own port,
APEX_DATA inside the folder, seeded from the live learning files), four tapes side by side, never more.
APEX_RULE_TODAY=1 + APEX_POOL_ASOF=2026-11-27: the account trades the pool and the admission rule of 27 Nov on every
day. Safe to start again: a tape whose folder already exists is skipped."""
import json
import glob, os, queue, subprocess, sys, threading, time
ROOT = r"D:\ApexOptions"
TICKS = os.path.join(ROOT, "data", "ticks")
BATCH = os.path.join(ROOT, "data", "replay", "batch")
PREFIX = os.environ.get("NIGHT_PREFIX", "today28")       # run folders are <PREFIX>_<day>; a variant run sets its own
LOG = os.path.join(BATCH, f"{PREFIX}_driver.log")
WORKERS = 4


def log(msg):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + msg + "\n")


def tapes():
    days = {}
    for p in glob.glob(os.path.join(TICKS, "2026-*.jsonl.gz")):
        d = os.path.basename(p)[:10]
        days[d] = days.get(d, 0) + os.path.getsize(p)
    # 30 Nov: tapes recorded after the run was defined are not part of it (the 30 Nov tape was picked up on a restart)
    last = os.environ.get("NIGHT_LAST_DAY", "2026-11-27")
    real = sorted(d for d, n in days.items() if n > 5_000_000 and d <= last)
    first = [d for d in ("2026-11-27", "2026-11-26", "2026-10-19", "2026-10-21", "2026-10-22") if d in real]
    return first + [d for d in reversed(real) if d not in first]


FAILED = []
DONE = ("ok",)                   # what replay_batch writes in manifest.json when every tape of the run finished
QUARANTINED = {"2026-10-19"}      # data/learning/defects.json: call quotes frozen until 10:57 - replayed, never counted


def _status(rid):
    try:
        with open(os.path.join(BATCH, rid, "manifest.json"), encoding="utf-8") as f:
            return str(json.load(f).get("status"))
    except (OSError, ValueError):
        return "no manifest"


def work(q):
    env = dict(os.environ, APEX_RULE_TODAY="1", APEX_POOL_ASOF="2026-11-27", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
               MKL_NUM_THREADS="1", PYTHONIOENCODING="utf-8")
    while True:
        try:
            d = q.get_nowait()
        except queue.Empty:
            return
        rid = f"{PREFIX}_{d}"
        if os.path.exists(os.path.join(BATCH, rid)):
            # 29 Nov (review): a folder is not proof of a finished run. replay_batch creates it before the first tick,
            # so a killed or crashed tape used to be skipped as done for good.
            st = _status(rid)
            if st in DONE:
                log(f"{d}: finished earlier, skipped")
            else:
                FAILED.append(d)
                log(f"{d}: folder exists but its manifest says '{st}' - NOT a finished run and NOT rerun here; "
                    f"move {rid} away and start again to redo it")
            continue
        t0 = time.time()
        log(f"{d}: start")
        with open(os.path.join(BATCH, rid + ".driver.out"), "w", encoding="utf-8") as fo:
            r = subprocess.run([sys.executable, "-m", "apex.replay_batch", os.path.join(TICKS, d + ".jsonl.gz"),
                                "--run-id", rid, "--seed", os.path.join(ROOT, "data")],
                               cwd=ROOT, env=env, stdout=fo, stderr=subprocess.STDOUT)
        st = _status(rid)
        if r.returncode != 0 or st not in DONE:
            FAILED.append(d)
        log(f"{d}: {'done' if r.returncode == 0 and st in DONE else 'FAILED'} rc={r.returncode} manifest={st} "
            f"in {(time.time() - t0) / 60:.0f} min" + ("  [QUARANTINED day: not evidence]" if d in QUARANTINED else ""))


if __name__ == "__main__":
    # 28 Nov 21:09: this file was run as "night_replay.py --help" to check it and started a second driver beside the
    # real one (stopped two minutes later, its four folders removed). It now starts only when told to in so many words.
    if sys.argv[1:] != ["--go"]:
        print("This starts a replay of every tape (about 3.6 hours a tape, four at a time).\n"
              "To start it: py -3.13 research/first_passage/night_replay.py --go\n"
              "Never start it while another copy is running: check data/replay/batch/today28_driver.log first.")
        sys.exit(2)
    os.makedirs(BATCH, exist_ok=True)
    try:                                                # keep Windows from idle-sleeping while this process lives
        import ctypes
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)
    except Exception:
        pass
    ts = tapes()
    log(f"driver start: {len(ts)} tapes, {WORKERS} at a time: {' '.join(ts)}")
    log(f"switches: APEX_VETO_OFF='{os.environ.get('APEX_VETO_OFF', '')}' (empty = the account's rule as it is)")
    q = queue.Queue()
    for d in ts:
        q.put(d)
    th = [threading.Thread(target=work, args=(q,)) for _ in range(WORKERS)]
    for i, t in enumerate(th):
        t.start(); time.sleep(20)                       # stagger the starts: each child parses its tape header first
    for t in th:
        t.join()
    log("driver finished" + (f"; NOT finished: {' '.join(sorted(FAILED))}" if FAILED else "; every tape finished")
        + f"; quarantined, not to be counted: {' '.join(sorted(QUARANTINED))}")
