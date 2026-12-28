"""real trades of the nine books + random_entry with their saved bracket and strength -> real.csv"""
from lib import *
T=pd.concat([Q.t30(),Q.early()]); T=T[T.book.isin(list(BK)+['random_entry'])]; R=[]
for d,g in T.groupby('day'):
    J=json.load(open(f'D:/ApexOptions/data/paper/{d}.json')); L=lab(d)
    for b,h in g.groupby('book'):
        raw={round(t['t_in'],2):t for t in J[b]['trades']}
        for r in h.itertuples():
            t=raw.get(round(r.t_in,2))
            if t is None: continue
            x=t.get('gx') or {}
            R.append(dict(day=d,book=b,i=int(r.t_in)-L.T,io=int(r.t_out)-L.T,dir=1 if r.rr=='CE' else -1,strike=int(r.strike),prem=r.ask if r.ask==r.ask else r.entry,cost=r.cost,ret=r.ret,spread=r.spread_pct,delta=t.get('delta_in'),
              st=strength(b,t.get('why','')),tp=x.get('tp'),sl=x.get('sl'),hold=x.get('hold'),stop_px=x.get('stop_px'),reason=r.reason,dte=r.dte,expiry=r.expiry,peak=r.peak_bid,after10=r.after10))
R=pd.DataFrame(R); R.to_csv(W+'data/real.csv',index=False); print(R.groupby('book').size(),len(T))
