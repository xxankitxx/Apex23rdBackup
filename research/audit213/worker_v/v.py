"""worker_v: own check of W1-W3. usage: v.py orig|copy race|lock|pointer|plain [hold_s]. All output under worker_v/data."""
import json, os, shutil, sys, threading, time
from pathlib import Path
from types import SimpleNamespace as NS
H=Path(__file__).resolve().parent; ROOT=Path("D:/ApexOptions")
which,mode=sys.argv[1:3]; hold=float(sys.argv[3]) if len(sys.argv)>3 else 0.
assert os.environ["APEX_PORT"]=="9498"
for k in list(os.environ):
    if k.startswith("APEX_") and k!="APEX_PORT": del os.environ[k]
priv=H/"doc210"/"drv"; data=H/"data"/f"{which}_{mode}"
shutil.rmtree(data,ignore_errors=True); (data/"learning").mkdir(parents=True)
for f in ("bench.json","expiry_switch.json"): shutil.copyfile(ROOT/"data/learning"/f,data/"learning"/f)
os.environ.update(APEX_DATA=str(priv),APEX_RESEARCH=str(priv/"research"),APEX_FAST="1",APEX_SUMMIT_LIVE="entry_plan_pressure",PYTHONPATH=str(ROOT))
sys.path.insert(0,str(ROOT)); base=ROOT
if which=="copy": base=H/"copy"; sys.path.insert(0,str(base))
os.chdir(base)
import psutil
from apex import config as C
from research.audits.doc210 import live_bridge as B
from research.audits.doc210.test_live_session import observation
assert C.PORT==9498 and Path(C.DATA_DIR).resolve()==priv.resolve() and (("worker_v" in B.__file__)==(which=="copy")),B.__file__
logs=[]; root=data/"shadow24_9498"
e=observation(time.time()); e.day=C.now_ist().date().isoformat()
def step():
    t=time.time(); d=t-e.now_s; o=e.ctx
    from datetime import datetime
    e.now_s=t; e.now_dt=datetime.fromtimestamp(t,C.IST); o["now_s"]=t; o["now_dt"]=e.now_dt; e._shadow24_time=int(t*1e9)
    link.after_step(e,True,time.perf_counter())
held=None
if mode=="pointer":
    root.mkdir(parents=True); (root/"current.txt").write_text("old"); held=open(root/"current.txt","rb")
link=B.Link(NS(DATA_DIR=str(data),PORT=9498,ROOT=str(base)),logs.append); name=link.shm.name
t0=time.perf_counter(); el=lambda: round(time.perf_counter()-t0,2)
p=psutil.Process(link.proc.pid); out=dict(which=which,mode=mode,hold=hold)
try:
    if mode=="race" and hold: p.suspend()
    beat=stop=None; susp=bool(mode=="race" and hold); cpu=None; locked=0; last=None; f=None
    while el()<(80 if beat is None else end):
        if susp and el()>=hold: p.resume(); susp=False
        if held and el()>=hold: held.close(); held=None; out["pointer_released_at"]=el()
        if beat is None and B.get(link.buf,B.HEART):
            c=p.cpu_times(); beat=el(); out["cpu_to_beat"]=round(c.user+c.system,2); end=beat+(16 if mode=="lock" else 6)
        if mode!="plain" or beat: step()
        if stop is None and link.paused: stop=el()
        if link.proc.poll() is not None: break
        if mode=="lock" and beat and link.seq and not locked and el()>beat+4:
            tgt=root/(root/"current.txt").read_text()/"comparison.json"; m=tgt.stat().st_mtime_ns
            if last is None: last=m
            if m!=last: last=m; f=el()+4.7
            if f and el()>=f:
                locked=el()
                h=open(tgt,"rb"); threading.Timer(hold,h.close).start()
        time.sleep(.1)
    out.update(first_beat=beat,stopped_at=stop,fault=B.ERROR.get(B.get(link.buf,B.FAULT)),sent=link.seq,taken=B.get(link.buf,B.TAIL),lock_at=locked,exit_before_close=link.proc.poll(),log=logs)
finally:
    if held: held.close()
    try: p.resume()
    except Exception: pass
    link.close()
out["returncode"]=link.proc.returncode
out["files"]=[f"{q.relative_to(root).as_posix().replace(q.parent.name,q.parent.name[:8])} {q.stat().st_size}" for q in sorted(root.rglob("*")) if q.is_file()]
for q in root.rglob("comparison.json"): r=json.loads(q.read_bytes()); out["report"]={k:r.get(k) for k in ("status","issues","steps","sent")}
for q in root.rglob("worker_error.txt"): out["err"]=q.read_text(encoding="utf-8")[-230:]
print(json.dumps(out,indent=1)); (H/f"r_{which}_{mode}_{hold:g}.json").write_text(json.dumps(out,indent=1))
