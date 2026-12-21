"""Serial, low-priority head start on completed historical tapes. No open-day tape access."""
import ctypes
import datetime as dt
import json
import msvcrt
import os
import subprocess
import sys
import time
from pathlib import Path

import psutil
import run

BASE = run.BASE
MIB = 1024**2


def room():
    return psutil.virtual_memory().available > 3600*MIB


class HistoryChild(subprocess.Popen):
    """Scope process checks to our own child. Never adjust another process."""
    def __init__(self, *a, **kw):
        kw['creationflags'] = subprocess.CREATE_NO_WINDOW | subprocess.IDLE_PRIORITY_CLASS
        super().__init__(*a, **kw)

    def wait(self, timeout=None):
        if timeout is not None:
            return super().wait(timeout)
        p = psutil.Process(self.pid)
        peak = 0
        last = 0
        while self.poll() is None:
            try:
                rss = p.memory_info().rss // MIB
                peak = max(peak, rss)
                avail = psutil.virtual_memory().available // MIB
                if time.monotonic()-last >= 60:
                    run.write(BASE/'history_health.json', dict(pid=self.pid, rss_mib=rss, peak_mib=peak,
                                free_mib=avail, at=time.time(), priority=int(p.nice())))
                    last = time.monotonic()
                if rss > 800 or avail < 2304:
                    run.batch.log(f"history resource stop pid {self.pid} rss {rss} available {avail} MiB")
                    self.terminate()
                    break
            except psutil.NoSuchProcess:
                break
            try:
                return super().wait(4)
            except subprocess.TimeoutExpired:
                pass
        return super().wait()


class Launcher:
    Popen = HistoryChild
    CREATE_NO_WINDOW = subprocess.CREATE_NO_WINDOW
    BELOW_NORMAL_PRIORITY_CLASS = subprocess.BELOW_NORMAL_PRIORITY_CLASS
    STDOUT = subprocess.STDOUT


def main():
    now = lambda: dt.datetime.now(run.IST)
    if now().date() != run.START.date() or now() >= run.START:
        raise SystemExit("Historical head start is only for the requested 21 Dec pre-close run.")
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    with (BASE/'driver.lock').open('a+b') as fp:
        fp.seek(0)
        msvcrt.locking(fp.fileno(), msvcrt.LK_NBLCK, 1)
        run.freeze()
        old = run.score.data(BASE.parent/'doc150'/'coverage.json')
        assert len(set(old['days'])) == 42 and max(old['days']) < run.ASOF
        if (BASE/'coverage.json').exists() and run.score.data(BASE/'coverage.json') != old:
            raise RuntimeError('Existing coverage differs')
        for p in psutil.process_iter(['pid','cmdline'], ad_value=None):
            if p.pid != os.getpid() and any(a.lower() in (str(run.batch.CODE/'worker.py').lower(),
                                             str(run.HERE.parent/'doc156/worker156.py').lower())
                                           for a in p.info['cmdline'] or []):
                raise RuntimeError("An earlier replay worker is still active")
        run.write(BASE/'coverage.json', old)
        trials = run.experiments()
        run.batch.log(f"serial history pid {os.getpid()} paused for handoff at {run.START.isoformat()}")
        try:
            finished = run.score.run_paths()[1]
            for day in sorted(old['days'],key=lambda d: d in finished):
                if now() >= run.START or (BASE/'pause').exists():
                    break
                if not room():
                    run.batch.log("history stopped for memory headroom")
                    break
                tape = run.batch.TICKS/(day+'.jsonl.gz')
                if not tape.is_file():
                    raise RuntimeError('Missing '+str(tape))
                trials.process(day)
                folder = run.score.run_paths()[1][day]
                run.bookcheck.collect(folder,day)
                run.batch.log('historical packet checks complete '+day)
        finally:
            run.batch.log('history driver released, post-close --go can resume')


def handover(pid):
    """Let an older serial driver finish its tape and checks before taking over."""
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    previous = psutil.Process(pid)
    if not any(a.replace(chr(92),"/").lower().endswith("doc151/history.py") for a in previous.cmdline()):
        raise RuntimeError("Unexpected driver")
    pause = BASE/"pause"
    token = "doc156-handoff-"+str(os.getpid())
    with pause.open("x",encoding="ascii") as f:
        f.write(token)
    try:
        run.batch.log(f"Doc 156 driver {os.getpid()} waiting on serial history pid {pid}")
        rc=previous.wait()
    finally:
        if pause.is_file() and pause.read_text(encoding="ascii")==token:
            pause.unlink()
    if rc or dt.datetime.now(run.IST)>=run.START:
        run.batch.log(f"Doc 156 handoff to post-close run. Prior driver result {rc}")
        raise SystemExit(rc)


if __name__ == "__main__":
    if sys.argv[1:2]==["--continue-after"]:
        handover(int(sys.argv[2]))
    main()
