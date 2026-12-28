import os; os.environ['APEX_PORT']='9810'; os.environ['APEX_DATA']='D:/ApexOptions/research/shadow30/agents/11_work/apexdata'
from lib import *; import sys,json,datetime as dt; sys.path.insert(0,'D:/ApexOptions')
from apex import greeks as G,config
from apex.engine.straddle_watch import StraddleWatch
import bisect
class H(list):                              # same rows as the engine's deque; its loops only ever use the last row at least 60/120/300/600 s old
    def __init__(s): super().__init__(); s.t=[]
    def append(s,r): list.append(s,r); s.t.append(r[0])
    def clear(s): list.clear(s); s.t.clear()
    def __iter__(s):
        n=s.t[-1]
        for o in(600,300,120,60):
            j=bisect.bisect_right(s.t,n-o)
            if j: yield list.__getitem__(s,j-1)
clock=sys.argv[1]; days=[d for d in B.days() if C(B.day(d)).dte==0]; out=[]; sp=[]
def ff(x):
    x=x.astype(float).copy(); x[~(x>0)]=np.nan; return pd.Series(x).ffill(limit=30).values
for d in days:
    D=B.day(d); c=C(D); t0=dt.datetime.fromisoformat(d+'T09:00:00+05:30'); spot=pd.Series(D.spot.astype(float)).ffill().values
    sec=np.arange(B.N); T=np.maximum(SEC(15,30)-sec,600)/(365*86400.); M={}
    for r in('CE','PE'):
        for K,k in c.t[r]: M[(K,r)]=ff((D.bid[k]+D.ask[k])/2)
    both=[K for K,_ in c.t['CE'] if (K,'PE') in M]; par=np.array([K+M[(K,'CE')]-M[(K,'PE')] for K in both]); far=np.abs(np.array(both)[:,None]-spot); par=np.where(far<=150,par,np.nan)
    F=np.nanmedian(par,0); F=spot+pd.Series(F-spot).ffill().fillna(0).values
    A={}
    def legs(K):
        if K in A: return A[K]
        ce,pe=M.get((K,'CE')),M.get((K,'PE'))
        if ce is None and pe is None: A[K]=None; return
        if ce is None: ce=np.maximum(pe+F-K,.05)
        if pe is None: pe=np.maximum(ce-F+K,.05)
        o={}
        for r,x in(('CE',ce),('PE',pe)):
            iv=G.implied_vol(x,F,np.full(B.N,float(K)),T,np.full(B.N,r=='CE'),iters=12); g=G.greeks(F,np.full(B.N,float(K)),T,iv,np.full(B.N,r=='CE')); o[r]=(x,g['delta'],g['gamma'],g['theta_min']*(375/1440 if clock=='right' else 1))
        A[K]=o; return o
    w=StraddleWatch(''); w.zero_dte=True; fired=set(); pos_until=-1; w.path=None; w.hist=H()
    spk=pd.Series(D.spot.astype(float)).ffill()
    for i in range(SEC(9,15)+3,SEC(15,0)):
        atm=int(round(spot[i]/50)*50); now=t0+dt.timedelta(seconds=i)
        rl=w.wants_roll()
        q=lambda K:(None if (o:=legs(K)) is None or not(np.isfinite(o['CE'][0][i]) and np.isfinite(o['PE'][0][i])) else ({r:(o[r][0][i],)*3 for r in o},{r:dict(delta=o[r][1][i],gamma=o[r][2][i],theta_min=o[r][3][i]) for r in o}))
        if rl is not None:
            x=q(rl)
            if x: w.roll(float(i),now,rl,x[0])
            else: w._roll_to=None
        x=q(w.K if w.K is not None else atm)
        if x is None: continue
        w.update(float(i),now,atm,x[0],x[1],spot[i])
        s=w.spike
        if not s or i<SEC(9,25) or i>=SEC(14,45) or i<pos_until or s['id'] in fired or s['age']>150: continue
        dd=w.legs[s['leg']]['ddelta']
        if dd is None or dd<.03: continue
        sg=1 if s['leg']=='CE' else -1                                   # market-state check, from Nifty alone
        p5=spot[i-300:i+1:15]; er5=abs(p5[-1]-p5[0])/max(1e-9,np.abs(np.diff(p5)).sum())
        gate=er5>=.35 and np.sign(p5[-1]-p5[0])==sg
        if not gate: continue
        k=D.ix.get(f"NIFTY|OPT|{d}|{int(w.K)}|{s['leg']}"); j=i+1
        if k is None or not D.ask[k,j]>0: out.append(dict(day=d,t_in=D.base+j,miss=1)); fired.add(s['id']); continue
        fired.add(s['id']); o=dict(day=d,t_in=float(D.base+j),i=j,rr=s['leg'],strike=w.K,age=s['age'],excess=s['excess0'],thr=s['thr'],er5=round(er5,2),miss=0)
        for nm,a in(('d12',12),('d20',20),('d30',30)): o[nm],o['j_'+nm]=nifx(D,k,j,sg,a,None,99999,trail=True,last=SEC(15,0))
        o['cost']=o['d12']; o['peak_bid']=peak(D,k,j,o['j_d12']); out.append(o); pos_until=o['j_d12']+60
    sp.append((d,len(w.spikes)))
    print(d,'spikes seen',len(w.spikes),'(last 12 kept)','trades',sum(x['day']==d and not x['miss'] for x in out),'no price',sum(x['day']==d and x['miss'] for x in out),flush=True)
x=pd.DataFrame(out); x.to_pickle(f'spike_{clock}.pkl'); y=x[x.miss==0]
for n,z in(('30',y[y.day.isin(Q.L30)]),('early',y[~y.day.isin(Q.L30)])): print(clock,n,'trades',len(z),{a:(round(z[a].mean(),2),int((z[a]<=0).sum())) for a in('d12','d20','d30')})
# calibration against the recorded trades
E=pd.concat([pd.read_pickle('own30.pkl'),pd.read_pickle('ownE.pkl')]); E=E[(E.book=='straddle_spike')&(E.dte==0)]
m=[(((y.day==r.day)&(y.rr==r.rr)&((y.t_in-r.t_in).abs()<=60)).any()) for r in E.itertuples()]; print('recorded expiry trades',len(E),'with a rebuilt buy within a minute',sum(m))
