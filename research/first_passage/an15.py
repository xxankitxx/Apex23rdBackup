"""29 Nov: the live-month figures quoted in docs/118 section 4, on the 56 real apex_edge trades: how fast Nifty moved after the entries against before, its lean, and how often it reached the stop and target distances."""
import json, math, sys, numpy as np
sys.path.insert(0, r"D:\ApexOptions\research\first_passage")
import fplab as L
FL=L.FL
A=json.load(open(r"D:\ApexOptions\research\audits\doc115_results\audit.json"))
rows=[]
for t in A["source_trades"]:
    if t["book"]!="apex_edge": continue
    D=FL.load_day(t["day"]); 
    if D is None: continue
    i=int(round(t["tin"]-D["t_open"])); io=int(round(t["tout"]-D["t_open"]))
    fw=FL._ffill0(np.asarray(D["fwd"],float)); call=t["side"]=="CE"; K=float(t["key"].split("|")[3]); d=1 if call else -1
    dl,gm,th=(float(x) for x in FL.greeks(fw[i],K,D["T"][i],float(t["iv_in"])/100,call))
    v=L.var_min(fw,i); sig=math.sqrt(v); e=t["entry"]
    a=L.need_pts(0.20*e+abs(th)*15,dl,gm,True); b=L.need_pts(0.10*e-abs(th)*15,dl,gm,False)
    j1=min(i+1800,L.N-1); f=d*(fw[i:j1+1]-fw[i]); fh=d*(fw[i:io+1]-fw[i])
    k=int(np.argmin(np.abs(D["K"]-K))); c=0 if call else 1
    q=D["opt"][:,k,c].astype(float); mid=0.5*(q[:,0]+q[:,1])
    # premium change actually seen when Nifty was b against / a with (first time), vs -10/+20
    ib=np.flatnonzero(fh<=-b); ia=np.flatnonzero(fh>=a)
    rows.append(dict(why=t["reason"].split(" ")[0],sig=sig,a=a,b=b,f30=f[-1],advh=-np.nanmin(fh),favh=np.nanmax(fh),adv30=-np.nanmin(f),fav30m=np.nanmax(f),
        z30=f[-1]/(sig*math.sqrt(30)), dl=abs(dl), dl_in=abs(t["delta_in"]) if t.get("delta_in") else np.nan,
        prem_at_b=100*(mid[i+ib[0]]/e-1) if len(ib) else np.nan, prem_at_a=100*(mid[i+ia[0]]/e-1) if len(ia) else np.nan,
        div=(t["iv_out"]-t["iv_in"]) if t.get("iv_out") else np.nan, dte=float(D["T"][i])*365, ret=t["ret"], day=t["day"], exp=D["dte0"],
        hold=(io-i)/60))
n=len(rows); g=lambda k: np.array([r[k] for r in rows],float)
print("n",n,"expiry-day",int(g("exp").sum()))
print("speed after/before k30 %.3f ; mean z30 %+.3f sd %.3f ; mean f30 %+.1f pts"%(math.sqrt(np.mean(g("f30")**2)/np.mean(30*g("sig")**2)), g("z30").mean(), g("z30").std(), g("f30").mean()))
print("Nifty reached -b within 30 min: %.1f %% ; within the hold: %.1f %% ; stopped: %.1f %%"%(100*np.mean(g("adv30")>=g("b")),100*np.mean(g("advh")>=g("b")),100*np.mean([r["why"]=="STOP" for r in rows])))
print("Nifty reached +a within 30 min: %.1f %% ; within the hold: %.1f %% ; target: %.1f %%"%(100*np.mean(g("fav30m")>=g("a")),100*np.mean(g("favh")>=g("a")),100*np.mean([r["why"]=="TARGET" for r in rows])))
print("premium when Nifty first stood b against: mean %.1f %% (n %d) ; when a with: mean %.1f %% (n %d)"%(np.nanmean(g("prem_at_b")),np.isfinite(g("prem_at_b")).sum(),np.nanmean(g("prem_at_a")),np.isfinite(g("prem_at_a")).sum()))
print("my delta %.3f engine delta_in %.3f ; iv change over hold mean %+.2f ; median a %.1f b %.1f sig %.2f ; days to expiry median %.1f"%(g("dl").mean(),np.nanmean(g("dl_in")),np.nanmean(g("div")),np.median(g("a")),np.median(g("b")),np.median(g("sig")),np.median(g("dte"))))
for nm,sel in (("STOP",[r for r in rows if r["why"]=="STOP"]),("TARGET",[r for r in rows if r["why"]=="TARGET"]),("TIME",[r for r in rows if r["why"]=="TIME"])):
    print(nm,len(sel),"mean adverse in hold / b: %.2f ; favourable / a: %.2f ; hold %.1f min ; ret %+.1f"%(np.mean([r["advh"]/r["b"] for r in sel]),np.mean([r["favh"]/r["a"] for r in sel]),np.mean([r["hold"] for r in sel]),np.mean([r["ret"] for r in sel])))
# by period
for nm,sel in (("to 12 Nov",[r for r in rows if r["day"]<"2026-11-13"]),("13-27 Nov",[r for r in rows if r["day"]>="2026-11-13"])):
    print(nm,len(sel),"stop %.0f target %.0f z30 %+.2f"%(100*np.mean([r["why"]=="STOP" for r in sel]),100*np.mean([r["why"]=="TARGET" for r in sel]),np.mean([r["z30"] for r in sel])))
