"""idea 7 on tape (opposite side after a stop + random control), idea 8 facts (index give-back at each t28_fwd buy), trend flags for fillers and random_entry"""
from simx import *
import collections
T=pd.read_pickle('T.pkl'); rng=np.random.default_rng(6); W=2700; BR=dict(arm=999.,lock=999.,mh=1800); RV=[]; FL=[]
def atm(D,expiry,rr,s,i):
    c=[]
    for k in D.keys:
        if not k.startswith(f'NIFTY|OPT|{expiry}|') or k[-2:]!=rr: continue
        x=int(k.split('|')[3]); q=D.ix[k]
        if abs(x-s)<=75 and D.ask[q,i]>0 and D.bid[q,i]>0 and not D.age[q,i]>5: c.append((abs(x-s),k))
    return min(c)[1] if c else None
def buy(D,day,expiry,rr,i):
    k=atm(D,expiry,rr,D.spot[i],i)
    if k is None: return None
    p=k.split('|'); r=collections.namedtuple('R','day expiry strike rr t_in entry spot_in lv kind origin')(day,expiry,int(p[3]),rr,0,0,0,'[]','x',0)
    return run(D,r,BR,(20,10),i)[:2]
for day,g in T.groupby('day'):
    D=B.day(day); sp=D.spot
    for r in g[g.book.isin(['t28_gap','t28_tt8','t28_mh15'])&g.kind.eq('pb')&g.reason.str.startswith('STOP')].itertuples():
        i=D.sec(r.t_out)+1; d=1 if r.rr=='CE' else -1
        if i>20700: continue
        o=buy(D,day,r.expiry,'PE' if d>0 else 'CE',i); z=[]
        for _ in range(8):
            q=buy(D,day,r.expiry,str(rng.choice(['CE','PE'])),int(rng.integers(1800,20700)))
            if q: z.append(q[0])
        RV.append((r.n,(sp[i]-r.origin)*d<=0,o[0] if o else np.nan,o[1] if o else -1,i,np.mean(z) if z else np.nan,len(z)))
    for r in g[g.book.isin(['t28_fwd','random_entry','t28_gap'])|g.kind.eq('fill')].itertuples():
        i=D.sec(r.t_in); d=1 if r.rr=='CE' else -1; a=max(901,i-W); x=sp[a:i+1]
        if len(x)<60: continue
        ih,il=int(np.nanargmax(x)),int(np.nanargmin(x)); ds=1 if ih>il else -1; R_=x[ih]-x[il]; e=x[ih] if ds>0 else x[il]
        FL.append((r.n,(sp[i]-sp[a])*d,(sp[i]-sp[901])*d,R_,ds*d,(e-sp[i])*ds/R_ if R_ else np.nan))
pd.DataFrame(RV,columns='n orig rev rs ri ctl nz'.split()).to_pickle('rv.pkl'); pd.DataFrame(FL,columns='n m45 mday rng45 same gb'.split()).to_pickle('fl.pkl'); print(len(RV),len(FL))
