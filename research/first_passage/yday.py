"""yesterday's five account trades through the production reach card (apex/engine/reach.py), from recorded inputs."""
import csv, json, re, math, numpy as np, fplab as L
from apex.engine import reach as R
FL=L.FL
D=FL.load_day("2026-11-27"); sp=FL._ffill0(D["sis"][:,2].astype(float))
dec=[json.loads(x) for x in open(r"D:\ApexOptions\data\paper\decisions_2026-11-27.jsonl")]
class B: pass
out=[]
for t in csv.DictReader(open(r"D:\ApexOptions\data\paper\trades_2026-11-27.csv")):
    h,m,s=(int(x) for x in t["time_in"].split(":")); i=(h*60+m-555)*60+s
    call=t["rr"]=="CE"; K=float(t["strike"]); e=float(t["entry"]); F=D["fwd"][i]
    iv=float(t["iv_in"])/100; dl,gm,th=(float(x) for x in FL.greeks(F,K,D["T"][i],iv,call))
    v=[d["edge"]["v_min30"] for d in dec if d["cls"]=="TAKEN" and d["time"]==t["time_in"]]
    v=v[0] if v else L.var_min(sp,i)
    b=B(); b.pos=None; b.ctl={}
    pbk="apex_edge" if "PULLBACK" in t["ep_type"] else "spot_orb45"
    from apex import config
    b.p=config.VARIANTS[pbk]; b.name=pbk
    ctx={"edge":{"v_min30":v},"now_s":float(i)}
    mm=re.search(r"(\d+)-pt impulse ([\d.]+) -> ([\d.]+) pulled back (\d+) % to ([\d.]+)", t["why"])
    if mm:
        rng,org,ext,pct,at=(float(x) for x in mm.groups()); d=1 if ext>org else -1
        seg=FL._ffill0(np.asarray(D["fwd"],float))[max(0,i-2700):i+1]; seg=seg-(seg[-1]-at)
        x=seg if d<0 else -seg; j=len(x)-1-int(np.nanargmin(x[::-1]))
        b.ctl["pb_trade"]={"rng":rng,"f":abs(ext-at)/rng}; ctx["pb"]={"ext_t":float(i-(len(seg)-1-j))}
    c=R.reach(ctx,{"bid":float(t["entry_bid"]),"delta":dl,"gamma":gm,"theta_min":th},e,b)
    out.append((t,c))
    sp_=c.get("speed") or {}
    print(f"{t['time_in']} {t['rr']} {pbk:10s} entry {e:7.2f} sigma {c.get('sigma_pts_root_min')} pts/rt-min, 1-sigma {c.get('one_sigma_pts')} pts | need +20%: {c['need'].get('20')} stop: {c['need'].get('stop')} z {c.get('z20')} | P10 {c['p'].get('10')} P20 {c['p'].get('20')} P30 {c['p'].get('30')} stop-first {c.get('p_stop_first')} | speed {sp_.get('pts_per_min')} {sp_.get('cls')} | actual peak {100*float(t['peak_pts'])/e:+.1f}% close {float(t['ret_pct']):+.1f}% {t['reason'][:22]} | {c['status']}")
print(); print(out[2][1]["commentary"])
