"""After-close scheduler for the frozen replay. Parallelism is across dates only."""
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
import os
import subprocess
import threading
import time
import traceback

import psutil

MIB = 1024 ** 2
PER_CHILD = 800
RESERVE = 3072
EMERGENCY = 2304
STAGGER = 30
MAX_DATES = 6


def capacity(physical, logical):
    return max(1, min(MAX_DATES, physical - 2, logical - 4))


def admission(cap, count, resident, free, cpu, elapsed):
    """Allow one more start only if even simultaneous per-worker peaks fit."""
    if count >= cap:
        return "at concurrency limit"
    if elapsed < STAGGER:
        return "staggering starts"
    if free < max(3600, RESERVE + PER_CHILD * (count+1) - resident):
        return "memory reserve"
    if cpu > (70 if count else 82):
        return "CPU reserve"
    return "ready"


def operating_hours(now):
    # The launch cutoff is earlier. This is a backstop for an unexpectedly slow day.
    return now.weekday() < 5 and 8 <= now.hour < 16


def check_orphans(run):
    """Even a driver crash must never leave us running two copies of a date."""
    scripts={str(p.resolve()).casefold() for p in
             (run.batch.CODE/"worker.py",run.HERE.parent/"doc156/worker156.py")}
    for p in psutil.process_iter(["name","cmdline"],ad_value=None):
        if (p.info["name"] or "").lower() not in ("python.exe","pythonw.exe"):
            continue
        if any(a.replace("/",chr(92)).casefold() in scripts for a in p.info["cmdline"] or []):
            raise RuntimeError(f"Existing replay worker {p.pid} outside driver lock. Check before resuming.")


class Fleet:
    """Own only the Popen handles created here. No messages or priority changes to live apps."""
    def __init__(self,run):
        self.run=run
        self.lock=threading.Lock()
        self.children={}
        self.stopped={}
        self.peak={}
        self.cooldown=0.
        self.cap=capacity(psutil.cpu_count(logical=False) or 2,psutil.cpu_count() or 2)

    def spawn(self,argv,**kw):
        folder,day=Path(argv[3]),argv[4]
        assert Path(argv[2])==self.run.HERE.parent/"doc156/worker156.py"
        assert folder.name.startswith(day+"_") and Path(kw["env"]["APEX_DATA"])==folder
        assert int(kw["env"]["APEX_PORT"])==30000+int(day[5:7])*100+int(day[8:])
        assert folder.parent in (self.run.BASE,self.run.BASE.parent/"doc156")
        kw["creationflags"]=subprocess.CREATE_NO_WINDOW | subprocess.IDLE_PRIORITY_CLASS
        with self.lock:
            if day in self.children:
                raise RuntimeError("Duplicate date "+day)
            if not self.run.permitted(datetime.now(self.run.IST)):
                self.stopped[day]="window"
                raise RuntimeError("Queue paused while seeding "+day)
            child=subprocess.Popen(argv,**kw)
            self.children[day]=(child,folder)
            return child

    def sample(self,now,free):
        active={}
        with self.lock:
            for day,(child,folder) in list(self.children.items()):
                if child.poll() is not None:
                    del self.children[day]
                    continue
                try:
                    rss=psutil.Process(child.pid).memory_info().rss//MIB
                except psutil.NoSuchProcess:
                    continue
                self.peak[day]=max(self.peak.get(day,0),rss)
                active[day]=dict(pid=child.pid,rss_mib=rss,peak_mib=self.peak[day])
            # Shed one child at a time for host pressure. Give Windows time to reclaim it.
            low=free<EMERGENCY and time.monotonic()>=self.cooldown
            for day in reversed(active):
                if day in self.stopped:
                    continue
                reason=("window" if operating_hours(now) else
                        "oversize" if active[day]["rss_mib"]>PER_CHILD else
                        "low memory" if low else None)
                if not reason:
                    continue
                child,folder=self.children[day]
                if child.poll() is not None:
                    continue
                # Leave an already completed engine alone while its evidence is committed.
                meta=folder/"run.json"
                if meta.exists() and self.run.score.data(meta).get("status")=="complete":
                    continue
                self.run.batch.log(f"resource stop {day} pid {child.pid} {reason} free={free}MiB")
                self.stopped[day]=reason
                child.terminate()
                if reason=="low memory":
                    low=False
                    self.cooldown=time.monotonic()+60
        return active


def audit(run,trials,day,folder):
    """Only one of these runs at a time, including all aggregate CSV writes."""
    import results156
    # A queued writer can begin substantially later than the engine finished.
    run.require_window()
    original=run.score.run_paths()[1][day]
    run.bookcheck.collect(original,day)
    run.require_window()
    run.bookcheck.collect(folder/"checks156",day)
    run.require_window()
    results156.publish()
    run.batch.log("both packet checks and interim report complete "+day)


def drive(run,trials,days,*,fleet=None,clock=time.monotonic,sleep=time.sleep,
          now=None,read_free=None,read_cpu=None,verify=audit):
    """Called under the Windows driver lock. Drain in-flight work on pause or error."""
    assert len(days)==len(set(days))
    fleet=fleet or Fleet(run)
    now=now or (lambda:datetime.now(run.IST))
    read_free=read_free or (lambda:psutil.virtual_memory().available//MIB)
    read_cpu=read_cpu or psutil.cpu_percent
    jobs,checks,retries={}, {}, {}
    queue=deque(days)
    load=deque(maxlen=5)
    last_launch=last_health=-float("inf")
    failure=None
    run.batch.log(f"after-close queue {len(days)} dates, cap {fleet.cap}, priority Idle")
    with ThreadPoolExecutor(max_workers=fleet.cap) as pool, ThreadPoolExecutor(max_workers=1) as writer:
        while queue or jobs or checks:
            local=now()
            free=read_free()
            load.append(read_cpu())
            active=fleet.sample(local,free)
            changed=False
            # Drain this invocation at the cutoff instead of parking a driver
            # (and its exclusive maintenance lease) until another session.
            paused=not run.permitted(local)
            for futures in (checks,jobs):
                for future in [f for f in futures if f.done()]:
                    day=futures.pop(future)
                    changed=True
                    try:
                        result=future.result()
                        if futures is jobs:
                            if paused or failure:
                                queue.appendleft(day)
                                run.batch.log("packet checks deferred "+day)
                            else:
                                checks[writer.submit(verify,run,trials,day,result)]=day
                    except Exception as exc:
                        stopped=fleet.stopped.pop(day,None) if futures is jobs else None
                        if stopped=="window" or (stopped=="low memory" and not retries.get(day)):
                            if stopped=="low memory":
                                retries[day]=1
                            queue.appendleft(day)
                            run.batch.log(f"retry from original seed later {day} ({stopped})")
                        else:
                            failure=failure or exc
                            run.batch.log(f"after-close error {day}\n"+traceback.format_exc())
            current=clock()
            mean=sum(load)/len(load)
            reason=("draining after error" if failure else "paused" if paused else
                    "cooling down" if current<fleet.cooldown else
                    "finishing" if not queue else
                    admission(fleet.cap,len(jobs),sum(v["rss_mib"] for d,v in active.items()
                              if d in jobs.values()),free,max(mean,load[-1]),current-last_launch))
            if reason=="ready":
                day=queue.popleft()
                jobs[pool.submit(trials.engine,day,fleet.spawn)]=day
                last_launch=current
                changed=True
                run.batch.log(f"dispatch {day} active={len(jobs)} cpu={mean:.1f}% free={free}MiB")
            if changed or current-last_health>=30:
                run.write(run.BASE/"afterclose_health.json",dict(at=local.isoformat(),driver=os.getpid(),
                    cap=fleet.cap,workers=active,submitted=list(jobs.values()),remaining=list(queue),
                    verifying=list(checks.values()),free_mib=free,cpu_percent=round(mean,1),
                    state=reason if jobs or checks or queue else ("failed" if failure else "drained"),
                    peak_mib=fleet.peak))
                last_health=current
            if not jobs and not checks:
                if failure:
                    raise failure
                if paused:
                    return False
                if not queue:
                    break
            sleep(4 if jobs or checks or run.closed(local) else 60)
    return True
