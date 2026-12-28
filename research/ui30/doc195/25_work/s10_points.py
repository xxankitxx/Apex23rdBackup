"""Agent 25: agent 02's points 1, 3, 4, 5 and the 'repeated quote' and 'thrown away seconds' shares, from my own window extract."""
import sys; sys.path.insert(0,'D:/ApexOptions/research/ui30/doc195/25_work'); import hdr
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import pickle, math, sys, collections, numpy as np, pandas as pd
sys.stdout.reconfigure(encoding='utf-8'); T,W=pickle.load(open("win.pkl","rb"))
def fee(q,v,buy,d): return 1.18*(20*math.ceil(q/(3510 if d<"2026-11-02" else 1755))+v*.0003563)+v*(.00003 if buy else .0015)
C=pd.read_pickle('cols.pkl.gz'); C['session']=C.session.astype(str); C['key']=C.key.astype(str); E={(r.session,r.key,round(r.t_in,3)):(r.entry_bid,r.entry_ask) for r in C[['session','key','t_in','entry_bid','entry_ask']].itertuples(index=False)}
held=thrown=rep=kept=0; R=[]
for n,i,j,s,A,G in W:
    t=T[n]; p=t["fe"] or t["a"]; q=t["q"]; d=t["d"]; sec=s+np.arange(len(A)); L=np.round(A.astype(float),2); l,b,bq,a,aq=L.T
    inside=(sec>i)&(sec<j); ok=(G==0)&(b>0)&(a>=b)&(bq>0)&(aq>0)&(a<=b*1.05)&inside
    held+=inside.sum(); thrown+=(inside&~ok).sum(); idx=np.where(ok)[0]; idx=idx[idx>0]; kept+=len(idx); rep+=int((L[idx,1:]==L[idx-1,1:]).all(1).sum())
    tt=sec+1-(t["t_in"]-t["base"]); w=ok&(tt<=60+1e-9)&(aq>=q); lo=L[w,3].min() if w.any() else None
    eb,ea=E.get((d,t["key"],round(t["t_in"],3)),(None,None)); f0=(eb-p)*q-fee(q,p*q,1,d)-fee(q,eb*q,0,d) if eb and eb==eb else None
    need=max(0,-t["out"]/q); R.append(dict(d=d,out=t["out"],ok=t["ok"],ok2=t["ok2"],f0=f0,ask=lo,cheap=lo is not None and lo<p-.001,enough=lo is not None and p-lo>=need-1e-5))
D=pd.DataFrame(R); D["ok"]=D.ok.astype(bool); D["ok2"]=D.ok2.astype(bool); D["cheap"]=D.cheap.astype(bool); D["enough"]=D.enough.astype(bool); los=D.out<0; win=D.out>0
print(f"held seconds {held}, left out {thrown} ({100*thrown/held:.1f} %); kept seconds whose bid, ask and sizes only repeat the second before {100*rep/kept:.1f} %")
print(f"at the purchase itself (recorded bid): red {int((D.f0<0).sum())} of {int(D.f0.notna().sum())}; winners {int((D.f0[win]<0).sum())} of {int(win.sum())}, losers {int((D.f0[los]<0).sum())} of {int(los.sum())}")
for nm,m in (("all 334",D.ok|~D.ok),("document",D.ok),("repaired",D.ok2)):
    x=D[m&los]; y=x[x.ask.notna()]; print(f"{nm:9s} losers {len(x)}, with a whole-order ask {len(y)}: cheaper {int(y.cheap.sum())}, enough {int(y.enough.sum())}")
    g=D[m].groupby('d').out.apply(lambda v: (max(0,np.cumsum(v.values).max()),np.cumsum(v.values)[-1])); up=[v for v in g if v[0]>0]; print(f"          days ever above zero {len(up)}, ended at or below {sum(v[1]<=0 for v in up)}")
