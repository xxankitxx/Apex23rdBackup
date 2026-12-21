"""Full-engine all-day replay. All generated market data lives in private replay directories."""
from pathlib import Path
import sys,os,json,shutil,time,subprocess,hashlib,ctypes,concurrent.futures,threading,traceback,gzip
from worker import ASOF,FIRST,sha,write
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BASE=ROOT/"data/replay/batch/doc149"
CODE=BASE/"code"
SEED=BASE/"seed"
TICKS=ROOT/"data/ticks"
LOCK=threading.Lock()

def seed(day,run):
    learn=run/"learning"
    learn.mkdir(parents=True)
    (run/"summit").mkdir()
    def load(f):
        return json.loads((SEED/f).read_bytes())
    def prev(z):
        return {k:v for k,v in z.items() if k<day}
    write(learn/"state.json",dict(champion="conductor",registered=FIRST,champion_since=FIRST,gates=[],retired=[],candidates={},log=[]))
    write(learn/"day_levels.json",prev(load("day_levels.json")))
    write(learn/"defects.json",load("defects.json"))
    norms=load("clock_norms.json")
    norms["days"]=prev(norms["days"])
    write(learn/"clock_norms.json",norms)
    bands=load("noise_band.json")
    bands["days"]={day:bands["days"][day]}
    bands.pop("next",None)
    write(learn/"noise_band.json",bands)
    write(run/"summit/ranges.json",prev({**load("historic_ranges.json"),**load("ranges.json")}))
    with (SEED/"days.jsonl").open("rb") as src, (learn/"days.jsonl").open("wb") as dst:
        for line in src:
            if line.strip() and json.loads(line)["day"]<day:
                dst.write(line)

def freeze():
    if (BASE/"frozen.json").exists():
        return
    BASE.mkdir(parents=True,exist_ok=True)
    shutil.copytree(ROOT/"apex",CODE/"apex",ignore=shutil.ignore_patterns("__pycache__","*.pyc"))
    shutil.copy2(HERE/"worker.py",CODE/"worker.py")
    # In this isolated copy only, use the current exit-floor settings on pre-21-Nov sessions too.
    f=CODE/"apex/engine/council/c20_9x.py"
    raw=f.read_bytes()
    assert raw.count(b"2026-11-21")==2
    f.write_bytes(raw.replace(b"2026-11-21",FIRST.encode()))
    SEED.mkdir()
    for name in ("day_levels.json","defects.json","clock_norms.json","days.jsonl","noise_band.json"):
        shutil.copy2(ROOT/"data/learning"/name,SEED/name)
    shutil.copy2(ROOT/"data/summit/ranges.json",SEED/"ranges.json")
    shutil.copy2(ROOT/"research/rest17dec/ranges/ranges.json",SEED/"historic_ranges.json")
    files={f.relative_to(BASE).as_posix():sha(f) for sub in (CODE,SEED) for f in sub.rglob("*") if f.is_file()}
    write(BASE/"frozen.json",dict(asof=ASOF,time=time.time(),files=files,exit_override="c20_9x threshold 2026-11-21 -> "+FIRST))

def log(msg):
    with LOCK, (BASE/"events.txt").open("a",encoding="utf8") as fp:
        print(time.strftime("%Y-%m-%d %H:%M:%S"),msg,file=fp,flush=True)

def task(day):
    for run in BASE.glob(day+"_*"):
        if (run/"run.json").exists() and json.loads((run/"run.json").read_bytes())["status"]=="complete":
            return
    run=BASE/(day+"_"+str(time.time_ns()))
    if shutil.disk_usage(BASE).free<3_000_000_000:
        raise RuntimeError("insufficient free space")
    seed(day,run)
    env={k:v for k,v in os.environ.items() if not k.startswith("APEX_")}
    env.update(APEX_FAST="1",APEX_DATA=str(run),APEX_RESEARCH=str(ROOT/"data/research"),
               APEX_PORT=str(30000+int(day[5:7])*100+int(day[8:])),APEX_POOL_ASOF=ASOF,
               APEX_SUMMIT_FROM=FIRST,APEX_RULE_TODAY="1",PYTHONIOENCODING="utf8",
               PYTHONUNBUFFERED="1",OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1")
    with (run/"worker.log").open("w",encoding="utf8") as out:
        proc=subprocess.Popen([sys.executable,"-B",str(CODE/"worker.py"),str(run),day,str(TICKS/(day+".jsonl.gz"))],
               cwd=CODE,env=env,stdout=out,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)
        log(f"started {day} pid {proc.pid}")
        rc=proc.wait()
        log(f"finished {day} rc {rc}")
        if rc:
            raise RuntimeError("engine failure for "+day)

def main():
    assert sys.argv[1:]==["--go"]
    freeze()
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    days=sorted({p.name[:10] for p in TICKS.glob("2026-*.jsonl.gz") if p.name[:10]<=ASOF})
    empty={}
    for d in days:
        parts=sorted(TICKS.glob(d+"*.jsonl.gz"))
        if sum(p.stat().st_size for p in parts)<5000000:
            n=sum(json.loads(l).get("k")=="p" for p in parts for l in gzip.open(p) if l.strip())
            if not n:
                empty[d]="No market packets"
    queue=[d for d in reversed(days) if d not in empty]
    priority=["2026-12-18","2026-10-21","2026-12-17","2026-12-15","2026-12-08","2026-11-17"]
    queue=priority+[d for d in queue if d not in priority]
    write(BASE/"coverage.json",dict(days=queue,empty=empty,quarantine=["2026-10-19"]))
    log(f"driver pid {os.getpid()} days {len(queue)}")
    failures=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
        jobs={}
        while queue or jobs:
            completed=[j for j in jobs if j.done()]
            for j in completed:
                day=jobs.pop(j)
                try:
                    j.result()
                except Exception:
                    failures.append(day)
                    log(traceback.format_exc())
            if len(failures)>=2 or (BASE/"pause").exists():
                if not jobs:
                    break
            elif queue:
                limit=int((BASE/"workers.txt").read_text().strip()) if (BASE/"workers.txt").exists() else 6
                if len(jobs)<limit:
                    d=queue.pop(0)
                    jobs[pool.submit(task,d)]=d
            time.sleep(3)
    log(f"driver finished failures={failures} remaining={queue}")
    if not failures and not queue and (HERE/"report.py").exists():
        res=subprocess.run([sys.executable,str(HERE/"report.py")],cwd=ROOT)
        log(f"report rc {res.returncode}")

if __name__=="__main__":
    main()
