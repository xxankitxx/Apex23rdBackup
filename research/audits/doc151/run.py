"""Freeze the four-account study separately from its post-close execution."""
from pathlib import Path
import ctypes, datetime as dt, gzip, json, os, re, sys, time
import worker
from worker import ASOF, FIRST, sha, write

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BASE=ROOT/"data/replay/batch/doc151"
PREV=HERE.parent/"doc150"
sys.path.insert(1,str(PREV))
# Reuse the tested worker launcher, historical-date filtering, pricing and packet checks.
import batch, score
assert batch.ASOF==ASOF and score.TRACK==worker.TRACK
batch.BASE=score.BASE=BASE
batch.HERE=HERE
batch.SEED=BASE/"seed"
batch.CODE=BASE/"code"
score.OUT=HERE/"results"
import bookcheck
assert bookcheck.BASE==BASE
IST=dt.timezone(dt.timedelta(hours=5,minutes=30))
START=dt.datetime(2026,12,21,16,tzinfo=IST)


def experiments():
    # Use this very instance of the frozen study when run.py is the entry point.
    sys.modules.setdefault("run",sys.modules[__name__])
    sys.path.insert(1,str(HERE.parent/"doc156"))
    import bridge156
    bridge156.prepare()
    return bridge156


def freeze():
    cert=BASE/"frozen.json"
    if not cert.exists():
        batch.freeze()
        # Keep all 42 existing session profiles unchanged. Monday uses Friday's
        # pre-session forecast. Its full-day outcomes are never a seed input.
        path=batch.SEED/"noise_band.json"
        bands=score.data(path)
        upcoming=bands["next"].copy()
        assert upcoming['asof']=="2026-12-18" and ASOF not in bands["days"]
        upcoming["to"]=upcoming.pop("asof")
        bands["days"][ASOF]=upcoming
        write(path,bands)
        manifest=score.data(cert)
        manifest["files"]["seed/noise_band.json"]=sha(path)
        manifest["shared"]={f:sha(PREV/f) for f in ("score.py","batch.py","bookcheck.py","metrics.py","verify.py")}
        manifest["profile_seed"]="next as of 2026-12-18"
        write(cert,manifest)
    manifest=score.data(cert)
    for k,h in manifest["files"].items():
        if sha(BASE/k)!=h:
            raise RuntimeError("Frozen input changed: "+k)
    for k,h in manifest["shared"].items():
        if sha(PREV/k)!=h:
            raise RuntimeError("Shared replay code changed: "+k)
    if sha(HERE/"worker.py")!=sha(batch.CODE/"worker.py"):
        raise RuntimeError("worker.py differs from frozen snapshot")
    print("Verified frozen snapshot",sha(cert),flush=True)


def closed(now):
    return now>=START and (now.weekday()>=5 or now.hour>=16 or now.hour<4)


# Keep the original frozen research start and ASOF above unchanged. This is a
# separate operational constraint, never a timer or an instruction to resume.
NOT_BEFORE = dt.datetime(2026, 12, 24, 16, tzinfo=IST)


def permitted(now, base=None):
    now = now.astimezone(IST)
    return now >= NOT_BEFORE and closed(now) and not ((base or BASE) / "pause").exists()


def require_window():
    if not permitted(dt.datetime.now(IST)):
        raise RuntimeError("Study paused, embargoed or outside the authorised after-close window")


def tape_files(ticks):
    # Match the replay reader's base names and numbered restarts. Stress-test
    # suffixes and unrelated captures cannot establish that a session exists.
    return [p for p in ticks.glob("2026-*.jsonl.gz")
            if re.fullmatch(r"2026-\d\d-\d\d(?:\.p[0-9]+)?\.jsonl\.gz",p.name)]


def inventory():
    ticks=batch.TICKS
    originals=score.data(BASE.parent/"doc150"/"coverage.json")
    recordings=tape_files(ticks)
    days=sorted({p.name[:10] for p in recordings if p.name[:10]<=ASOF})
    empty={}
    for day in days:
        parts=sorted(p for p in recordings if p.name[:10]==day)
        if ticks/(day+".jsonl.gz") not in parts:
            raise RuntimeError("Missing base recording for "+day)
        if sum(p.stat().st_size for p in parts)<5_000_000:
            if not any(json.loads(line).get("k")=="p" for p in parts for line in gzip.open(p) if line.strip()):
                empty[day]="No market packets"
    queue=[d for d in reversed(days) if d not in empty]
    if not set(originals["days"])<=set(queue):
        raise RuntimeError("A prior recording is missing")
    if ASOF not in queue:
        raise RuntimeError("Monday's tape is absent or empty. Check the recorder before proceeding.")
    if not set(queue)<=set(score.data(batch.SEED/"noise_band.json")["days"]):
        raise RuntimeError("A tape lacks its dated profile")
    fresh=[p for p in recordings if p.name[:10]==ASOF]
    if not fresh or max(f.stat().st_mtime for f in fresh)>time.time()-120:
        raise RuntimeError("Recording is still changing")
    write(BASE/"coverage.json",dict(days=queue,empty=empty,quarantine=originals["quarantine"]))
    return queue


def run():
    require_window()
    # Set our lease first. If nightly won a simultaneous start, back off.
    # This also covers seed creation and aggregate checks without a worker.
    before = sys.path[:]
    try:
        sys.path.insert(0, str(ROOT / "research"))
        import nightly_all as maintenance
    finally:
        sys.path[:] = before
    lease = maintenance.Lock(str(ROOT / "data" / "summit_comparison.lock"))
    if not lease.acquire():
        raise RuntimeError("A research comparison is already active")
    try:
        for key in ("nightly.lock", "forecast_lab/live.lock"):
            if maintenance.lock_held(str(ROOT / "data" / key)):
                raise RuntimeError("Defer comparison until maintenance and live Forecast Lab have stopped")
        _drive()
    finally:
        lease.release()


def _drive():
    require_window()
    import afterclose,psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    afterclose.check_orphans(sys.modules[__name__])
    require_window()
    freeze()
    require_window()
    queue=inventory()
    require_window()
    trials=experiments()
    import results156
    require_window()
    results156.publish()
    batch.log("driver pid "+str(os.getpid()))
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    try:
        _,done=score.run_paths()
        queue = [d for d in queue if d not in done or not (done[d] / "bookcheck.json").is_file()
                 or trials.needs_work(d)]
        if not afterclose.drive(sys.modules[__name__],trials,queue):
            batch.log("after-close queue paused after active dates drained")
            return
        for day,p in score.run_paths()[1].items():
            require_window()
            bookcheck.collect(p,day)
        from report151 import report
        require_window()
        report()
        require_window()
        trials.finalize()
        batch.log("verified and reported")
    finally:
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)


def main():
    if sys.argv[1:] not in (["--freeze"],["--go"],["--report"]):
        raise SystemExit("Choose --freeze, --go, or --report")
    require_window()
    import msvcrt
    BASE.mkdir(exist_ok=True,parents=True)
    with (BASE/"driver.lock").open("a+b") as fp:
        fp.seek(0)
        while True:
            try:
                msvcrt.locking(fp.fileno(),msvcrt.LK_NBLCK,1)
                break
            except OSError:
                # The single historical worker finishes its current tape before
                # releasing this very same lock. Never start a parallel batch.
                if sys.argv[1]!="--go" or not permitted(dt.datetime.now(IST)):
                    raise
                import psutil
                if not any(any(Path(a).name=="history.py" and "doc151" in a
                               for a in p.info["cmdline"] or [])
                           for p in psutil.process_iter(["cmdline"],ad_value=None)):
                    raise
                print("Waiting for serial history worker to hand over",flush=True)
                time.sleep(30)
                fp.seek(0)
        if sys.argv[1]=="--go":
            run()
        else:
            freeze()
            if sys.argv[1]=="--report":
                from report151 import report
                report()


if __name__=="__main__":
    main()
