# the sample without a server: what it publishes while held, at a sale and flat
import sys, time, json; sys.path.insert(0,"D:/ApexOptions"); sys.stdout.reconfigure(encoding="utf-8")
from apex import preview_server as P, config
t0=time.time(); S=P.Sample(); m,a=S.m,S.a; print("made", round(time.time()-t0,1),"s")
print([(d["pos"]["src"],d["pos"]["time_in"],d["row"]["time_out"],d["row"]["reason"],d["row"]["net_rs"],d["row"]["capital_after"]) for d in a.deals])
def show(i,full=True):
    t=m.t0+i+.5; t1=time.time(); s=S.state(t,full); f=S.files(t); json.dumps(s,allow_nan=False,default=P._plain); json.dumps(f,allow_nan=False,default=P._plain)
    p=s["pos"]; v=s["voice"]
    print("\n==",s["now"],"took",round(time.time()-t1,2),"s")
    print("pos",p and {k:p[k] for k in ("strike","rr","src","lots","last","ret_pct","premium_stop_pct","premium_target_pct","time_exit","max_hold_s","hold_s","on_spot")}, "trades",[(x["time_out"],x["net_rs"]) for x in s["trades"]][:3])
    print("voice",v.get("mode"),"|",v.get("headline"),"|",v.get("buys_until"),"| waits",[(w["src"],w["side"],w["points"],w["state"],w["text"][:90]) for w in v.get("waits") or []])
    print("events",[ (e["t"],e["k"],e["x"][:230]) for e in s["events"][:2]])
    c=s["commentary"]; print("remarks",c and [(x["time"],x["tone"],x["text"]) for x in c["items"][:4]])
    print("accounts",[(r["label"][:40],r["trades"],r["gross"],r["holding"]) for r in s["conductor"]["parallel"]])
    g=f["agree"]; print("agree",(g.get("trade") or {}).get("open"),len(g.get("agree") or []),len(g.get("disagree") or []),"card",f["trade_card"].get("held"),f["trade_card"].get("ready"))
for i in (2795,2900,2960,3560,3572,3725): show(i)
j=a.deals[2]["sold"]
for i in (j,j+200): show(i)
print("deals",len(a.deals))
