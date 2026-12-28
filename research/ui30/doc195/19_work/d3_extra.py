"""Before any cost (middle to middle), the size of the costs, and why the document's archive flatters: an option is in it when some book bought it that day, earlier or later."""
from stats import *
bt=Boot(); S=U['sp180']; f=lambda v:'%+.2f'%v
def ci(z,m,v):
    v=v[m].astype(float); ok=np.isfinite(v); e,b=bt(z['di'][m][ok],v[ok]); return f"{f(e)} ({f(np.nanpercentile(b,2.5))} to {f(np.nanpercentile(b,97.5))})"
for nm,m,p in (('at once',S,''),('stayed 60 s',S&U['stay'],'L'),('at once, ordinary',S&~U['exp'],''),('at once, expiry',S&U['exp'],''),('stayed, ordinary',S&U['stay']&~U['exp'],'L'),('stayed, expiry',S&U['stay']&U['exp'],'L')):
    print(nm.ljust(20),'before costs, 1/3/10 min',*(ci(U,m,U[p+'mid%d'%h]) for h in range(3)),'| costs',*(ci(U,m,U[p+'mid%d'%h]-U[p+'res%d'%h]) for h in range(3)))
for nm,m in (('UP',S),):
    a=U['ask'][m]; print('price paid, middle',np.median(a),'spread, middle % (one second later)',round(float(np.median(U['spread'][m])),2),'ask above the line, middle %',round(float(np.median(U['over'][m])),2),'share of breaks with no rise in the last minute',round(float((U['mv'][m]<=0).mean()),3))
g,h_=S&U['ark'],S&~U['ark']
for h in range(3):
    v=U['res%d'%h]; e1,b1=bt(U['di'][g],v[g].astype(float)); e2,b2=bt(U['di'][h_],v[h_].astype(float)); z=b1-b2; print(MIN[h],'min: in the archive',f(e1),'not in it',f(e2),'difference',f(e1-e2),f"({f(np.nanpercentile(z,2.5))} to {f(np.nanpercentile(z,97.5))})",'| before costs',ci(U,g,U['mid%d'%h]),ci(U,h_,U['mid%d'%h]))
# was the option already bought by some book when it broke? (then its presence in the archive is no hindsight)
import csv
B={}
with open(R+'research/books25dec/trades_tape.csv',encoding='utf-8') as fh:
    for r in csv.DictReader(fh):
        k=(r['day'],f"NIFTY|OPT|{r['expiry']}|{int(float(r['strike']))}|{r['rr']}"); t=float(r['t_in']); B[k]=min(B.get(k,1e18),t)
t0={d:base_of(d)+900 for d in DAYS}; idx=np.flatnonzero(S); first=np.array([B.get((U['day'][j],U['key'][j]),np.nan)-t0[U['day'][j]]-U['i'][j] for j in idx])
ar=U['ark'][idx]; print('breaks in the archive',ar.sum(),'with a purchase in the tape',np.isfinite(first[ar]).sum(),'; not in the archive but with a purchase',np.isfinite(first[~ar]).sum())
be=np.zeros(len(S),bool); af=be.copy(); no=be.copy(); be[idx[np.nan_to_num(first,nan=1e9)<=0]]=True; af[idx[(first>0)]]=True; no[idx[~np.isfinite(first)]]=True
for nm,m in (('some book had bought it before the break',be),('a book bought it only later that day',af),('no book bought it that day',no)):
    print(nm.ljust(42),int(m.sum()),'| after charges 1/3/10 min',*(ci(U,m,U['res%d'%h]) for h in range(3)),'| lost',*(int((U['res%d'%h][m]<=0).sum()) for h in range(3)))
