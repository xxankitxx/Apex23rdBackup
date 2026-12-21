"""placebo: refuse exactly N signals by coin flips (asked signals only: the account was flat and its own rules said yes).
   usage: s3_placebo.py MODE  (any35 | lead30 | lead35 | far23)   appends to placebo2_MODE.jsonl for ~70 s
   Each paper trade gets a random number; a signal is refused when its number is under the day's cut. The cut starts the same on
   every day; single days are then re-run with a higher or lower cut until the count is exactly N. Outcomes are never looked at."""
import akit as A, time, json, os, sys, random
from akit import *
mode=sys.argv[1]; target={"any35":35,"lead30":30,"lead35":35,"far23":23}[mode]
fn=f"placebo2_{mode}.jsonl"; done=sum(1 for _ in open(fn)) if os.path.exists(fn) else 0
G=BK.g_rule(60,30); t0=time.time(); f=open(fn,"a")
def make(seed,q):
    def rule(day,trig,m,t,closed,ctx):
        b=m["book"]; k=(day,b,round(float(t["t_in"])))
        if mode=="far23":
            if G(day,trig,m,t,closed,ctx): return "G"
            ft=BK.FE.get(k)
            if b!="ts_c20_9y" or not ft or ft["dte"]<3: return None
        elif mode.startswith("lead") and b!="ts_c20_9y": return None
        return "P" if random.Random(f"{seed}|{k}").random()<q else None
    return rule
cnt=lambda ref: sum(r["rule"]=="P" for r in ref)
seed=done; q0={"any35":0.125,"lead30":0.2,"lead35":0.23,"far23":0.4}[mode]
while time.time()-t0<62:
    rg=random.Random(f"adj{seed}"); res={d:R.account_day(d,make(seed,q0)) for d in DAYS}; qd={d:q0 for d in DAYS}
    n=sum(cnt(res[d][1]) for d in DAYS); it=0
    while n!=target and it<400:
        it+=1; d=rg.choice(DAYS); q=min(1.0,qd[d]*1.6+0.02) if n<target else qd[d]*0.6
        r=R.account_day(d,make(seed,q)); n2=n-cnt(res[d][1])+cnt(r[1])
        if abs(n2-target)<abs(n-target): res[d]=r; qd[d]=q; n=n2
    if n!=target: f.write(json.dumps({"seed":seed,"fail":True})+"\n"); seed+=1; continue
    by={d:res[d][0] for d in DAYS}; ref=[x for d in DAYS for x in res[d][1]]
    a=walk(by,DAYS); c=walk(by,DAYS,0.005,25e5); l=walk(by,LIVE); P=[r for r in ref if r["rule"]=="P"]
    f.write(json.dumps({"seed":seed,"end":a["end_rs"],"trades":a["trades"],"lost":a["lost"],"fall":a["deepest_fall_pct"],"costs":c["end_rs"],"live":l["end_rs"],
                        "ref_lost":sum(r["ret_pct"]<=0 for r in P),"ref_won":sum(r["ret_pct"]>0 for r in P),"ref_big":sum(r["ret_pct"]>=20 for r in P),"n_ref":len(ref)})+"\n"); f.flush()
    seed+=1
print(mode,"rows now",sum(1 for _ in open(fn)),"in",round(time.time()-t0),"s")
