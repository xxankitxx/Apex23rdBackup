import akit as A, time, json, os, math, collections
from akit import *
base,_=R.run(None)
def r3(rule):
    def f(day,trig,m,t,closed,ctx):
        c=dict(ctx); c["lead"]="ts_c20_9y"; c["feat"]=BK.FE.get((day,m["book"],round(float(t["t_in"]))))
        return rule(day,trig,m,t,closed,c)
    return f
bg,ref=R.run(r3(BK.bg()))
key=lambda x:(x["src"],round(float(x["t_in"])))
out={}
# 1. decomposition in log terms (ignores lot rounding)
lg=lambda ts: sum(math.log(float(t["exit"])/float(t["entry"])) for t in ts)
tot_b=sum(lg(base[d]) for d in DAYS); tot_g=sum(lg(bg[d]) for d in DAYS)
gone=[];new=[]
for d in DAYS:
    kb={key(x):x for x in base[d]}; kg={key(x):x for x in bg[d]}
    gone+=[(d,x) for k,x in kb.items() if k not in kg]; new+=[(d,x) for k,x in kg.items() if k not in kb]
r=lambda x:100*(float(x["exit"])/float(x["entry"])-1)
print("log four %.3f  log BG %.3f  diff %.3f = x%.2f ; rupee ratio x%.2f"%(tot_b,tot_g,tot_g-tot_b,math.exp(tot_g-tot_b),3869237074/339132844))
print("trades in four not in BG:",len(gone),"lost",sum(r(x)<=0 for _,x in gone),"log sum %.3f"%sum(math.log(1+r(x)/100) for _,x in gone))
print("trades in BG not in four:",len(new),"lost",sum(r(x)<=0 for _,x in new),"log sum %.3f"%sum(math.log(1+r(x)/100) for _,x in new))
for d,x in new: print("  NEW",d,x["src"],x["rr"],time.strftime("%H:%M",time.gmtime(float(x["t_in"])+19800)),round(r(x),1))
refk={(q["day"],q["book"],q["time"]) for q in ref}
print("refused first-hand (asked and refused):",len(ref),"log sum of their own returns %.3f"%sum(math.log(1+q["ret_pct"]/100) for q in ref))
out["decomp"]={"log_four":tot_b,"log_bg":tot_g,"gone":len(gone),"gone_log":sum(math.log(1+r(x)/100) for _,x in gone),"new":len(new),"new_log":sum(math.log(1+r(x)/100) for _,x in new),"new_lost":sum(r(x)<=0 for _,x in new)}
# per-day log gain of BG over four
pd={d:lg(bg[d])-lg(base[d]) for d in DAYS}
top=sorted(pd.items(),key=lambda kv:-kv[1])
print("per-day log gain BG-four, top 8:",[(d,round(v,3)) for d,v in top[:8]]); print("bottom 5:",[(d,round(v,3)) for d,v in top[-5:]])
print("days changed",sum(abs(v)>1e-12 for v in pd.values()),"sum top5 %.3f of total %.3f"%(sum(v for _,v in top[:5]),sum(pd.values())))
out["per_day_log_gain"]=pd
# 2. the IV reading: timing and what it stands for
L=[(d,x) for d in DAYS for x in base[d] if x["src"]=="ts_c20_9y"]
miss=[(d,x) for d,x in L if BK.FE.get((d,"ts_c20_9y",round(float(x["t_in"])))) is None]
print("Leader account trades",len(L),"without a reading (pass B unseen):",len(miss))
allL=[(d,t) for d in DAYS for t in K.C.load()[d]["books"].get("ts_c20_9y",[])]
print("Leader paper trades",len(allL),"no reading",sum(BK.FE.get((d,"ts_c20_9y",round(float(t["t_in"])))) is None for d,t in allL))
gap=[float(t["t_in"])-float(t.get("trigger_t") or t["t_in"]) for d,t in allL]
print("t_in - trigger_t: min %.2f max %.2f"%(min(gap),max(gap)))
# recompute the reading independently for the refused B trades: IV at trig-1 from the tape
from apex import fastlab as FL
import numpy as np
chk=[]
for d,t in allL:
    f=BK.FE.get((d,"ts_c20_9y",round(float(t["t_in"]))))
    if not f: continue
    D=R.fl(d); trig=float(t.get("trigger_t") or t["t_in"]); i=int(round(trig-D["t_open"]))-1
    Ks=D["K"].astype(float); j=int(np.argmin(np.abs(Ks-float(t["strike"])))); c=0 if t["rr"]=="CE" else 1
    # only seconds <= i are touched here
    q=D["opt"][:i+1,j,c].astype(float); mid=0.5*(q[:,0]+q[:,1]); ok=np.isfinite(mid)&(q[:,0]>0)&(q[:,1]>0)
    Fw=D["fwd"][:i+1]; okf=np.isfinite(Fw)&(Fw>0)
    if not ok.any() or not okf.any(): continue
    # feat.py carries bid and ask forward separately, then IV forward; redo from the last valid pieces
    bi=np.nonzero(np.isfinite(q[:,0])&(q[:,0]>0))[0][-1]; ai=np.nonzero(np.isfinite(q[:,1])&(q[:,1]>0))[0][-1]; fi=np.nonzero(okf)[0][-1]
    m=0.5*(q[bi,0]+q[ai,1]); iv=float(FL.iv_of(np.array([Fw[fi]]),Ks[j],np.array([D["T"][i]]),np.array([m]),c==0)[0])*100
    chk.append((abs(iv-f["iv"]) if iv==iv else None, i-min(bi,ai), i-fi, f["iv"], f["dte"], d, t))
ok=[c for c in chk if c[0] is not None]
print("readings rebuilt from seconds up to trig-1 only:",len(ok),"max difference %.4f"%max(c[0] for c in ok),"; over 0.05 apart:",sum(c[0]>0.05 for c in ok),"; rebuilt as nan",len(chk)-len(ok))
print("age of quote used (s): max",max(c[1] for c in chk),"forward age max",max(c[2] for c in chk))
# what low IV stands for: days to expiry
iv_acct=[(BK.FE[(d,"ts_c20_9y",round(float(x["t_in"])))]["iv"],BK.FE[(d,"ts_c20_9y",round(float(x["t_in"])))]["dte"],d,r(x)) for d,x in L if (d,"ts_c20_9y",round(float(x["t_in"]))) in BK.FE]
thr=float(np.percentile([a[0] for a in iv_acct],15)); print("15th percentile of the Leader's account trades, all 36 days:",thr,"bkit THR",BK.THR)
bins=collections.OrderedDict()
for iv,dte,d,rr in iv_acct:
    k=int(dte) ; b=bins.setdefault(k,[0,0,0,0.0]); b[0]+=1; b[1]+=iv<thr; b[2]+=(iv<thr and rr<=0); b[3]+=iv
print("whole days to expiry: [Leader account trades, under the line, of those lost, mean IV]")
for k in sorted(bins): print("  dte",k,bins[k][:3],round(bins[k][3]/bins[k][0],2))
low=[a for a in iv_acct if a[0]<thr]; hi=[a for a in iv_acct if a[0]>=thr]
print("under line: n",len(low),"lost",sum(a[3]<=0 for a in low),"mean ret %.2f"%np.mean([a[3] for a in low]),"| over: n",len(hi),"lost",sum(a[3]<=0 for a in hi),"mean ret %.2f"%np.mean([a[3] for a in hi]))
print("days with a low-IV Leader trade:",sorted(collections.Counter(a[2] for a in low).items()))
print("time of day of low-IV:",sorted(round(BK.tod(x["t_in"]),1) for d,x in L if BK.FE.get((d,"ts_c20_9y",round(float(x["t_in"]))),{"iv":99})["iv"]<thr))
out["iv_by_dte"]={k:bins[k] for k in bins}; out["thr"]=thr
json.dump(out,open("s2_audit.json","w"),indent=1,default=str)
