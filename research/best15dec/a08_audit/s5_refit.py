"""honest re-fit of B + G as a METHOD: the B line (a percentile of the Leader's IV) and the two rest lengths are chosen on some days
and read on other days. 280 settings: percentile 0(off),5,10,15,20,25,30,40 x Leader rest 0,15,30,45,60,90,120 x all-rest 0,15,30,45,60."""
import akit as A, json, math, itertools, time, numpy as np
from akit import *
t0=time.time()
base,_=R.run(None)
PCT=[0,5,10,15,20,25,30,40]; LR=[0,15,30,45,60,90,120]; FR=[0,15,30,45,60]
GRID=[(p,l,f) for p in PCT for l in LR for f in FR]
ivs={d:[BK.FE[(d,"ts_c20_9y",round(float(x["t_in"])))]["iv"] for x in base[d] if x["src"]=="ts_c20_9y"] for d in DAYS}   # the Leader's account trades, no rule
paper={d:sorted(BK.FE[(d,"ts_c20_9y",round(float(t["t_in"])))]["iv"] for t in K.C.load()[d]["books"].get("ts_c20_9y",[])) for d in DAYS}
cache={}
def dayrun(d,thr,l,f):
    k=(d,l,f,sum(v<thr for v in paper[d]) if thr else 0)
    if k not in cache:
        g=BK.g_rule(l,f)
        def rule(day,trig,m,t,closed,ctx):
            msg=g(day,trig,m,t,closed,ctx)
            if msg: return msg
            if thr and m["book"]=="ts_c20_9y" and BK.FE[(day,"ts_c20_9y",round(float(t["t_in"])))]["iv"]<thr: return "B"
        cache[k]=R.account_day(d,rule)
    return cache[k]
def thr_of(train,p):
    v=[x for d in train for x in ivs[d]]
    return float(np.percentile(v,p)) if p and v else 0.0
def build(train,setting,apply_days):
    p,l,f=setting; thr=thr_of(train,p); return {d:dayrun(d,thr,l,f)[0] for d in apply_days}, [r for d in apply_days for r in dayrun(d,thr,l,f)[1]]
def money(by,days): return walk(by,days)["end_rs"]
def choose(train):
    best=None; allr=[]
    for s in GRID:
        by,_=build(train,s,train); m=money(by,train); allr.append((m,s))
        if best is None or m>best[0]: best=(m,s)
    return best,sorted(allr,reverse=True)
out={"grid":len(GRID)}
H1,H2=DAYS[:18],DAYS[18:]
def card(by,days):
    a=walk(by,days); c=walk(by,days,0.005,25e5); return {"end":a["end_rs"],"lost":a["lost"],"trades":a["trades"],"fall":a["deepest_fall_pct"],"costs":c["end_rs"]}
for nm,tr,te in (("choose on first 18, read last 18",H1,H2),("choose on last 18, read first 18",H2,H1)):
    (m,s),allr=choose(tr); by,ref=build(tr,s,te)
    fx,_=build(DAYS,(15,60,30),te)                  # the published B + G (line from all 36 days)
    fx_tr,_=build(tr,(15,60,30),te)                 # B + G's settings, the line from the training days only
    rank=[x[1] for x in allr].index((15,60,30))+1
    # how the training half's top 10 settings did on the unseen half, and the unseen half's own rank of the chosen one
    te_all=sorted(((money(build(tr,g,te)[0],te),g) for g in GRID),reverse=True); te_rank=[x[1] for x in te_all].index(s)+1
    top10=[money(build(tr,g[1],te)[0],te) for g in allr[:10]]
    o={"chosen":s,"line":thr_of(tr,s[0]),"chosen_money_on_its_own_half":m,"rank_of_15_60_30_on_training_half":rank,"unseen":{"four":card(base,te),"chosen":card(by,te),"BG_as_published":card(fx,te),"BG_15_60_30_line_from_training_half":card(fx_tr,te)},
       "refused_unseen":[sum(r["ret_pct"]<=0 for r in ref),sum(0<r["ret_pct"]<20 for r in ref),sum(r["ret_pct"]>=20 for r in ref)],
       "rank_of_chosen_on_unseen_half_of_280":te_rank,"training_top10_on_unseen_median":int(np.median(top10)),"training_top10_settings":[x[1] for x in allr[:10]],
       "settings_beating_four_on_unseen_of_280":sum(x[0]>money(base,te) for x in te_all),"median_setting_on_unseen":int(np.median([x[0] for x in te_all])),"best_setting_on_unseen":te_all[0]}
    out[nm]=o; print(nm); print(json.dumps(o,indent=0,default=str)); print(round(time.time()-t0),"s",len(cache),flush=True)
json.dump(out,open("s5_refit.json","w"),indent=1,default=str)
import pickle; pickle.dump(cache,open("s5_cache.pkl","wb"))
