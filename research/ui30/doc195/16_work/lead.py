# The one friendly figure, looked at harder (hindsight: chosen after the results). lead.py <folder>
from stats16 import *
import sqlite3
S=sys.argv[1]; A_,_,(P,PC),D=tables(S,"r"); Z=[np.load(q) for q in sorted(glob.glob(S+"/money_*.npz"),key=lambda q:int(q.rsplit("_",1)[1][:-4]))]; Q=np.concatenate([z["Q"] for z in Z]); r=Q[:,0].astype(int); p=lambda c:P[r,PC.index(c)].astype(float); z=lambda q:np.nan_to_num(p(q)); bal=.045*(z("Ds")*z("Ss")-z("Dr")*z("Sr")); s=np.sign(bal); day=p("day").astype(int)
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True); EXP=dict(con.execute("select day,expiry from expiries"))
x=Q[:,3]; ok=np.isfinite(x); n30=s*p("n30"); o=np.argsort(-np.where(ok,x,-1e9)); print("looks",len(x),"priced",int(ok.sum()),"mean",round(x[ok].mean(),2),"middle",round(float(np.median(x[ok])),2),"without the best 5:",round(np.delete(x[ok],np.argsort(-x[ok])[:5]).mean(),2),"without the best 10:",round(np.delete(x[ok],np.argsort(-x[ok])[:10]).mean(),2))
print("best ten:",[(D[day[i]],f"{int(555+p('t')[i])//60:02d}:{int(555+p('t')[i])%60:02d}",round(x[i],1),round(Q[i,4]),round(n30[i],1),"expiry" if EXP.get(D[day[i]])==D[day[i]] else "") for i in o[:10]])
ex=np.array([EXP.get(D[d])==D[d] for d in day]); 
for nm,m in (("expiry day",ex),("other days",~ex)): print("  ",nm,int((m&ok).sum()),"looks, a trade",round(x[m&ok].mean(),2),"index points",round(n30[m&ok].mean(),2))
print("   largest share by day:",[(D[d],round(float(np.nansum(x[day==d])),1)) for d in sorted(set(day),key=lambda d:-np.nansum(x[day==d]))[:5]],"sum of all",round(float(np.nansum(x)),1))
