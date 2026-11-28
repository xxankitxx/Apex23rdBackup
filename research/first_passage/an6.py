"""the production reach card (apex/engine/reach.py) on the ACTUAL apex_edge trades: predicted chance vs what happened."""
import json, re, math, numpy as np, fplab as L
from apex.engine import reach as R
from apex import config
FL=L.FL
A=json.load(open(r"D:\ApexOptions\research\audits\doc115_results\audit.json"))
class B: pass
rows=[]
for t in A["source_trades"]:
    if t["book"]!="apex_edge": continue
    D=FL.load_day(t["day"])
    if D is None: continue
    i=int(round(t["tin"]-D["t_open"])); io=int(round(t["tout"]-D["t_open"]))
    fw=FL._ffill0(np.asarray(D["fwd"],float)); call=t["side"]=="CE"; K=float(t["key"].split("|")[3])
    if not t.get("iv_in") or not np.isfinite(fw[i]): continue
    dl,gm,th=(float(x) for x in FL.greeks(fw[i],K,D["T"][i],float(t["iv_in"])/100,call))
    v=L.var_min(fw,i)
    k=int(np.argmin(np.abs(D["K"]-K))); c=0 if call else 1
    bid=D["opt"][:,k,c,0].astype(float)
    b=B(); b.ctl={}; b.pos=None; b.p=config.VARIANTS["apex_edge"]
    card=R.reach({"edge":{"v_min30":v},"now_s":float(i)},{"bid":bid[i] if np.isfinite(bid[i]) else None,"delta":dl,"gamma":gm,"theta_min":th},t["entry"],b)
    if card["status"]=="unavailable": continue
    r=100*(bid[i+1:io+1]/t["entry"]-1); pk=np.nanmax(r) if np.isfinite(r).any() else np.nan
    rows.append(dict(day=t["day"],p10=card["p"]["10"],p20=card["p"]["20"],p30=card["p"]["30"],ps=card["p_stop_first"],z=card["z20"],
                     tgt=t["reason"].startswith("TARGET"),stp=t["reason"].startswith("STOP"),h10=pk>=10,ret=t["ret"],dte0=D["dte0"]))
n=len(rows); print("actual apex_edge trades with a reach card:",n, "(expiry-day ones:",sum(r["dte0"] for r in rows),")")
print("  +20 %%: predicted %.1f, happened %.1f (%d of %d)"%(np.mean([r["p20"] for r in rows]),100*np.mean([r["tgt"] for r in rows]),sum(r["tgt"] for r in rows),n))
print("  +10 %% shown on the bid: predicted %.1f, happened %.1f"%(np.mean([r["p10"] for r in rows]),100*np.mean([r["h10"] for r in rows])))
print("  stop first: predicted %.1f, happened %.1f"%(np.mean([r["ps"] for r in rows]),100*np.mean([r["stp"] for r in rows])))
rows.sort(key=lambda r:r["p20"]); h=n//2
for nm,x in (("lower half by predicted chance",rows[:h]),("upper half",rows[h:])):
    print(f"  {nm}: n {len(x)} predicted +20 % {np.mean([r['p20'] for r in x]):.1f}  happened {100*np.mean([r['tgt'] for r in x]):.1f}  mean return {np.mean([r['ret'] for r in x]):+.2f}  losers {sum(r['ret']<0 for r in x)}")
for nm,x in (("to 12 Nov",[r for r in rows if r["day"]<"2026-11-13"]),("13-27 Nov",[r for r in rows if r["day"]>="2026-11-13"])):
    print(f"  {nm}: n {len(x)} predicted {np.mean([r['p20'] for r in x]):.1f} happened {100*np.mean([r['tgt'] for r in x]):.1f}")
y=np.array([r["tgt"] for r in rows],float); p=np.array([r["p20"] for r in rows])/100
print("  Brier: reach %.4f, constant 22 %% %.4f, old displayed odds (doc 115: 52.5 %% mean) %.4f"%(np.mean((p-y)**2),np.mean((0.22-y)**2),np.mean((0.525-y)**2)))
