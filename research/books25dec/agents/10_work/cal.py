# does the minute bench tell the same story as real seconds? same buys (next minute's open), same exits, on the taped days
from sim import *
import sim,pickle
V=[(s,None) for s in('core','y','ts','e','h','t','st15')]+[('y',('R2',1,2)),('y',('R2',3,2)),('y',('R1',30)),('y',('R3',0)),('y',('R3',10))]
E=pickle.load(open('s1.pkl','rb'))[1]
def bars(x):
    y=pd.Series(x[900:900+375*60].astype(float)).ffill().bfill().values.reshape(375,60); return np.stack([y[:,0],y.max(1),y.min(1),y[:,-1]],1)
def path(a,swap):
    O,H,L,C=a.T; up=(C>=O)^swap; p=np.stack([O,np.where(up,L,H),np.where(up,H,L),C],1); w=np.linspace(0,1,21)[:-1]
    return np.concatenate([p[:,[i]]+(p[:,[i+1]]-p[:,[i]])*w for i in range(3)],1).ravel()
class F: pass
res=[]
for d,g in E.groupby('day'):
    D=B.day(d); FK=[]
    for sw in(False,True):
        f=F(); f.day=d+str(sw); f.spot=np.full(24600,np.nan); f.spot[900:900+22500]=path(bars(D.spot),sw); FK.append(f)
    for r in g.itertuples():
        k=D.ix[B.key(r)]; s=((D.sec(r.t_in)-900)//60+1)*60+900; ce=r.rr=='CE'; iv=r.iv_in if r.iv_in==r.iv_in else 12
        e=float(D.bid[k,s])
        if not e>5 or s>22000: continue
        a=[prep(D,k,s,e,ce,r.exp,r.strike,iv,r.dte)]; b=bars(D.bid[k])
        for sw,f in zip((False,True),FK):
            f.bid=np.full((1,24600),np.nan); f.bid[0,900:900+22500]=path(b,sw); a.append(prep(f,0,s,e,ce,r.exp,r.strike,iv,r.dte))
        if any(x is None for x in a): continue
        res.append((r.exp,[[run(P,*v)[0] for v in V] for P in a]))
ex=np.array([r[0] for r in res]); Z=np.array([r[1] for r in res])
for nm,q in(('EXPIRY',ex),('OTHER',~ex)):
    print(nm,q.sum())
    for j,v in enumerate(V): print('%-14s real seconds %+5.2f (vs y %+5.2f) | minute path %+5.2f (%+5.2f) | swapped %+5.2f (%+5.2f)'%(v[0] if v[1] is None else v[1],*sum(([Z[q,p,j].mean(),(Z[q,p,j]-Z[q,p,1]).mean()] for p in range(3)),[])))
