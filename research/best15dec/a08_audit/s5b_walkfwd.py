"""day-by-day walk-forward: for day k (10th day on) the settings (and the B line) are chosen on days 1..k-1 only."""
import json, time, pickle, collections, numpy as np
import s5_refit as S
from s5_refit import *
t0=time.time(); WF=DAYS[9:]; picks=[]; wf={}; wfref=[]; ex15={}; ex15ref=[]
for k in range(9,36):
    tr=DAYS[:k]; d=DAYS[k]; (m,s),allr=choose(tr)
    by,ref=build(tr,s,[d]); wf[d]=by[d]; wfref+=ref
    by2,ref2=build(tr,(15,60,30),[d]); ex15[d]=by2[d]; ex15ref+=ref2
    picks.append({"day":d,"chosen":s,"line":round(thr_of(tr,s[0]),2),"line_15pct_so_far":round(thr_of(tr,15),2),"rank_of_15_60_30":[x[1] for x in allr].index((15,60,30))+1})
fx,fxref=build(DAYS,(15,60,30),WF)
rf=lambda ref:[sum(r["ret_pct"]<=0 for r in ref),sum(0<r["ret_pct"]<20 for r in ref),sum(r["ret_pct"]>=20 for r in ref)]
res={"days":len(WF),"four":card(base,WF),"BG_as_published":dict(card(fx,WF),refused=rf(fxref)),"walk_forward_all_three_chosen":dict(card(wf,WF),refused=rf(wfref)),
     "BG_60_30_line_from_earlier_days_only":dict(card(ex15,WF),refused=rf(ex15ref))}
for nm,by in (("wf",wf),("ex15",ex15),("fx",fx)):
    key=lambda x:(x["src"],round(float(x["t_in"]))); ch=[d for d in WF if {key(x) for x in by[d]}!={key(x) for x in base[d]}]
    lg=lambda ts: sum(np.log(float(t["exit"])/float(t["entry"])) for t in ts)
    res["days_better_worse_"+nm]=[sum(lg(by[d])>lg(base[d]) for d in ch),sum(lg(by[d])<lg(base[d]) for d in ch)]
    res["live10_"+nm]=card(by,LIVE)
res["live10_four"]=card(base,LIVE)
res["picks"]=picks; res["chosen_counts"]=collections.Counter(str(p["chosen"]) for p in picks).most_common()
# without the walk-forward's best two days
lgd={d:sum(np.log(float(t["exit"])/float(t["entry"])) for t in wf[d])-sum(np.log(float(t["exit"])/float(t["entry"])) for t in base[d]) for d in WF}
top=sorted(WF,key=lambda d:-lgd[d])[:2]; rest=[d for d in WF if d not in top]
res["wf_gain_by_day_top5"]=[(d,round(float(np.exp(lgd[d])),2)) for d in sorted(WF,key=lambda d:-lgd[d])[:5]]; res["wf_loss_days"]=[(d,round(float(np.exp(lgd[d])),2)) for d in sorted(WF,key=lambda d:lgd[d])[:5]]
res["without_wf_best_two_days"]={"days_removed":top,"four":card(base,rest),"walk_forward":card(wf,rest),"BG_as_published":card(fx,rest)}
for k,v in res.items():
    if k!="picks": print(k,v)
for p in picks: print(p)
json.dump(res,open("s5b_walkfwd.json","w"),indent=1,default=str); print(round(time.time()-t0),"s")
