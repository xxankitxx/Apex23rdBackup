import akit as A, time, json, os
from akit import *
t0=time.time(); base,_=BK.run(FOUR); t1=time.time(); bg,ref=BK.run(FOUR,BK.bg()); t2=time.time()
print("times",round(t1-t0,2),round(t2-t1,2))
print("four",mywalk(ex(base)),"BG",mywalk(ex(bg)),"refused",len(ref))
# independent walk from the saved card
card=json.load(open(os.path.join(os.path.dirname(A.HERE),"cards","four_BG.json")))
led=card["ledger"]; print("card all36",card["all36"]); print("card ledger rows",len(led),"walk",mywalk([(r["entry"],r["exit"]) for r in led]))
# check lots/pnl row by row
cap=1e5;bad=0
for r in led:
    lots=int(cap//(r["entry"]*65)); pnl=lots*65*(r["exit"]-r["entry"]); cap+=pnl
    if lots!=r["lots"] or abs(round(cap)-r["money_after"])>1: bad+=1
print("ledger rows that disagree",bad,"end",round(cap))
# r3kit engine-pool path
def r3rule(day,trig,m,t,closed,ctx):
    c=dict(ctx); c["lead"]="ts_c20_9y"; c["feat"]=BK.FE.get((day,m["book"],round(float(t["t_in"]))))
    return BK.bg()(day,trig,m,t,closed,c)
t3=time.time(); by3,ref3=R.run(r3rule); print("r3 time",round(time.time()-t3,1))
print("r3kit pool path BG",mywalk(ex(by3)),"refused",len(ref3))
b3,_=R.run(None); print("r3kit four",mywalk(ex(b3)))
key=lambda x:(x["src"],round(float(x["t_in"])))
print("same trades both paths:",all([key(x) for x in bg[d]]==[key(x) for x in by3[d]] for d in DAYS))
import collections
print("refused by rule",collections.Counter(r["rule"][:12] for r in ref),"by book",collections.Counter(r["book"] for r in ref))
print("refused L/W",sum(r["ret_pct"]<=0 for r in ref),sum(r["ret_pct"]>0 for r in ref),"max",max(r["ret_pct"] for r in ref))
json.dump({"ref":ref},open("s1_refused.json","w"),indent=1)
for r in ref: print(r)
