import akit as A, json, math, itertools, numpy as np
from akit import *
base,_=R.run(None)
def r3(rule):
    def f(day,trig,m,t,closed,ctx):
        c=dict(ctx); c["lead"]="ts_c20_9y"; c["feat"]=BK.FE.get((day,m["book"],round(float(t["t_in"]))))
        return rule(day,trig,m,t,closed,c)
    return f
bg,ref=R.run(r3(BK.bg())); bo,_=R.run(r3(BK.b_rule())); go,_=R.run(r3(BK.g_rule()))
out={}
BGA=walk(bg,DAYS); FA=walk(base,DAYS)
# placebo
for mode,lab in (("any35","35 signals of any book refused by coin flip"),("lead30","30 Leader signals refused by coin flip"),("far23","rule G kept; 23 Leader signals 3+ days from expiry refused by coin flip instead of filter B")):
    rows=[json.loads(l) for l in open(f"placebo2_{mode}.jsonl")]; rows=[r for r in rows if not r.get("fail")]
    e=np.array([r["end"] for r in rows]); lo=np.array([r["lost"] for r in rows]); c=np.array([r["costs"] for r in rows]); lv=np.array([r["live"] for r in rows]); rl=np.array([r["ref_lost"] for r in rows])
    cmp_lost=27 if mode!="far23" else 16
    o={"what":lab,"draws":len(rows),"money_median":int(np.median(e)),"money_p5":int(np.percentile(e,5)),"money_p95":int(np.percentile(e,95)),"money_max":int(e.max()),
       "share_of_draws_beating_four_money":round(float((e>FA["end_rs"]).mean()),3),"draws_with_money_at_or_over_BG":int((e>=BGA["end_rs"]).sum()),
       "lost_median":int(np.median(lo)),"lost_min":int(lo.min()),"lost_p5":int(np.percentile(lo,5)),"draws_with_lost_at_or_under_BG(94)":int((lo<=BGA["lost"]).sum()),
       "refused_losers_median":int(np.median(rl)),"refused_losers_max":int(rl.max()),
       "costs_median":int(np.median(c)),"draws_costs_at_or_over_BG":int((c>=walk(bg,DAYS,0.005,25e5)["end_rs"]).sum()),"live_median":int(np.median(lv)),"draws_live_at_or_over_BG":int((lv>=walk(bg,LIVE)["end_rs"]).sum())}
    out["placebo_"+mode]=o; print(mode,json.dumps(o,indent=0))
print("B alone",walk(bo,DAYS),"\nG alone",walk(go,DAYS))
out["B_alone"]=walk(bo,DAYS); out["G_alone"]=walk(go,DAYS); out["four"]=FA; out["BG"]=BGA
# leave one / two days out
def pair(days): 
    a=walk(bg,days); b=walk(base,days); return a["end_rs"],b["end_rs"],a["lost"],b["lost"],a["trades"],b["trades"]
l1=[]
for d in DAYS:
    x=pair([q for q in DAYS if q!=d]); l1.append({"out":d,"bg":x[0],"four":x[1],"ratio":round(x[0]/x[1],2),"bg_lost":x[2],"four_lost":x[3]})
rat=[r["ratio"] for r in l1]; print("leave-one-out: ratio BG/four min %.2f median %.2f max %.2f; BG money min %s max %s"%(min(rat),np.median(rat),max(rat),min(r["bg"] for r in l1),max(r["bg"] for r in l1)))
print(" worst five:",sorted(l1,key=lambda r:r["ratio"])[:5])
l2=[]
for a,b in itertools.combinations(DAYS,2):
    x=pair([q for q in DAYS if q not in (a,b)]); l2.append((x[0]/x[1],a,b,x[0],x[1]))
rr=np.array([v[0] for v in l2]); print("leave-two-out: 630 pairs, ratio min %.2f p5 %.2f median %.2f max %.2f; pairs where BG <= four: %d"%(rr.min(),np.percentile(rr,5),np.median(rr),rr.max(),(rr<=1).sum()))
print(" worst three pairs:",sorted(l2)[:3]); print(" BG money over the pairs: min",min(v[3] for v in l2),"median",int(np.median([v[3] for v in l2])))
out["leave_one_out"]=l1; out["leave_two_out"]={"pairs":len(l2),"ratio_min":float(rr.min()),"ratio_p5":float(np.percentile(rr,5)),"ratio_median":float(np.median(rr)),"worst":[list(map(str,v)) for v in sorted(l2)[:5]],"bg_money_min":min(v[3] for v in l2)}
# best five days of B+G's gain over four (log gain that day)
lg=lambda ts: sum(math.log(float(t["exit"])/float(t["entry"])) for t in ts)
gain={d:lg(bg[d])-lg(base[d]) for d in DAYS}; top=sorted(DAYS,key=lambda d:-gain[d])[:5]
rm=[]
for i,d in enumerate(top):
    x=pair([q for q in DAYS if q!=d]); y=pair([q for q in DAYS if q not in top[:i+1]])
    rm.append({"day":d,"gain_x":round(math.exp(gain[d]),2),"without_it":{"bg":x[0],"four":x[1],"ratio":round(x[0]/x[1],2)},"without_it_and_those_above":{"bg":y[0],"four":y[1],"ratio":round(y[0]/y[1],2),"bg_lost":y[2],"four_lost":y[3]}})
    print(rm[-1])
out["best_five_days_removed"]=rm
chg=[d for d in DAYS if abs(gain[d])>1e-12]; print("days changed",len(chg),"better",sum(gain[d]>0 for d in chg),"worse",sum(gain[d]<0 for d in chg))
print("19 unchanged days: BG==four by construction. On the 17 changed days alone: BG",pair(chg)[:2])
# also BG's own best money days removed
# 5. live days with costs, and halves
for nm,days in (("live10",LIVE),("first18",DAYS[:18]),("last18",DAYS[18:]),("no_big",[d for d in DAYS if d not in K.BIG]),("replay26",[d for d in DAYS if d not in LIVE])):
    o={}
    for lab,by in (("four",base),("B",bo),("G",go),("BG",bg)):
        a=walk(by,days); c=walk(by,days,0.005,25e5); o[lab]={"end":a["end_rs"],"lost":a["lost"],"trades":a["trades"],"fall":a["deepest_fall_pct"],"costs_end":c["end_rs"],"costs_lost":c["lost"]}
    out[nm]=o; print(nm,o)
# live refusals
lr=[r for r in ref if r["day"] in LIVE]; print("live refused",len(lr),"lost",sum(r["ret_pct"]<=0 for r in lr),"by rule",{k:sum(r["rule"].startswith(k) for r in lr) for k in ("B","G")})
# costs at other rates on live days
for rate in (0.0025,0.005,0.01):
    print("live, cost a side",rate,{lab:walk(by,LIVE,rate,25e5)["end_rs"] for lab,by in (("four",base),("BG",bg))})
json.dump(out,open("s4_lodo.json","w"),indent=1,default=str)
