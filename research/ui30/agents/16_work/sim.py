"""The Lab, fed the recorded day from that morning's own saved learning, with the account's trades as 'held'. Writes only here."""
import json,os,sys,time
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"
R=r"D:\ApexOptions"; sys.path.insert(0,R); W=os.path.dirname(os.path.abspath(__file__))
import numpy as np, datetime as dt
from apex import config
from apex.forecast_lab import core as C, tape
from apex.forecast_lab.live import dumps_payload
C.STALE_SIM_S=90; C.time_ok=lambda *a,**k: True
day=sys.argv[1]; marks=set(sys.argv[2].split(","))
tr=json.load(open(f"{R}/data/paper/{day}.json"))["conductor"]["trades"]
exp=str(np.load(tape.parts_for(day)[0])["expiry"])
st=json.load(open(f"{R}/data/forecast_lab/state_morning_{day}.json"))
lab=C.Lab(state=None,options=True,brain=None); print(lab.load(st,bounds=True)[1],flush=True)
lab.days_dir=os.path.join(W,"days"+day[-2:])
orig=lab.step
def eng(t):
    h=next((x for x in tr if x["t_in"]<=t<x["t_out"]),None)
    pos=None if h is None else dict(key="x",strike=h["strike"],rr=h["rr"],expiry=exp,entry=h["entry"],qty=h["qty"],t_in=h["t_in"],book=h["src"],rules={})
    return dict(account=dict(reason="flat",owner=h and h["src"],pos=h and "x"),pos=pos,old_rows=[],expiry=exp,t=t)
ms=[dt.datetime.fromisoformat(f"{day}T{m}+05:30").timestamp() for m in marks]
def step(inp):
    t=inp["t"]; inp["engine"]=eng(t); lab.simulate=any(-40<=t-m<=2 for m in ms) or any(x["t_in"]<=t<x["t_out"] for x in tr) and int(t)%60<6; orig(inp)
lab.step=step
out=open(f"{W}/trace_{day}.jsonl","w"); a=time.time()
def on(lb,t):
    if int(t)%5 and dt.datetime.fromtimestamp(t,config.IST).strftime("%H:%M:%S") not in marks: return
    p=lb.panel(); hm=p.get("now") or ""
    if hm in marks: open(f"{W}/pay/{day}_{hm.replace(':','')}.json","w").write(dumps_payload(p))
    pl=p.get("plain") or {}; v=pl.get("verdict") or {}; s=p.get("stand") or {}
    x={q["h"]:q for q in p.get("path") or []}
    f=lambda h:(x[h]["mu"]/x[h]["sd"] if h in x and x[h]["sd"] else None)
    out.write(json.dumps(dict(t=hm,F=p.get("F"),ok=p.get("ok"),stale=p.get("stale"),warm=p.get("warm"),v=v.get("word"),conf=v.get("conf"),stand=s.get("word") if s.get("ok") else None,S=s.get("strength"),
        z1=f(60),z2=f(120),r5=((((p.get("earned")or{}).get("range_h")or{}).get("fut")or{}).get("300")or{}).get("status"),rent=(p.get("rent")or{}).get("ratio"),
        held=bool(p.get("held")),buy=(p.get("earned")or{}).get("buy_h"),dirh=[k for k,q in ((p.get("earned")or{}).get("dir_h")or{}).items() if q.get("earned")],nopt=len(p.get("options")or[]),feed=len(pl.get("feed")or[]),
        race=[(b["tag"],b["side"],(b["race"]or{}).get("up"),(b["race"]or{}).get("down"),b["now"],b["strike"]) for b in pl.get("board")or[]]),default=float)+"\n")
for q in tape.parts_for(day): tape.feed(lab,q,on_second=on)
out.close(); print("done",round(time.time()-a),flush=True)
