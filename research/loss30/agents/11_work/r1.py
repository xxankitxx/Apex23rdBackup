import sys,warnings,numpy as np,pandas as pd; warnings.filterwarnings('ignore'); sys.path.insert(0,'D:/ApexOptions/research/loss30/agents/11_work'); from y1 import *
from lib import sell; Q=L.Q; F=L.facts(); BK='straddle_spike futures_only premium_momentum fade_switch fade_switch_r002 fade20 fade60 fade60x fade3x random_entry'.split(); FD=BK[5:9]
X=F[F.book.isin(BK)].copy().reset_index(drop=True); X['ab']=X.delta.abs().fillna(.55); g=np.where(X.rr=='CE',1,-1)
X['excess']=X.prem60-X.ab*X.nifty60/(X.entry/(1+X.prem60/100))*100; X['pays']=12*X.ab/X.ask*100
Y=pd.read_pickle(O+'y.pkl'); Yr=pd.concat([x.sample(40,random_state=11) for _,x in Y.groupby('day')]).reset_index(drop=True); LOG=[]; rng=np.random.default_rng(5)
odd=set(L.L30[::2]); 
IX={d:i for i,d in enumerate(L.ALL)}
def dv(c,day): return (np.exp(np.bincount(day,np.log1p(c/100),len(L.ALL)))-1)*100
def dd(t): return pd.Series(dv(t.cost.values,t.day.map(IX).values.astype(int)) if len(t) else np.zeros(len(L.ALL)),index=L.ALL)
def rep(idea,setting,bk,o,n,drop=False):
    if len(o)==0: return
    a,b=dd(o),dd(n); z=b-a; m=o[['id','day','cost']].merge(n[['id','day','cost']],on='id',how='outer',suffixes=('','_n')); m['day']=m.day.fillna(m.day_n)
    m=m[~((m.cost-m.cost_n).abs()<=.005)]; ch=m.groupby('day').size().reindex(L.ALL).fillna(0).astype(int).values
    LOG.extend(zip([idea]*46,[setting]*46,[bk]*46,L.ALL,a.round(3).values,b.round(3).values,ch))
    l,e=z[L.L30],z[L.E16]; f=lambda t:f"{int((t.cost<=0).sum())}/{len(t)} {t.cost.mean():+.2f}" if len(t) else '0'
    ol,nl=o[o.period=='last30'],n[n.period=='last30']; oe,ne=o[o.period!='last30'],n[n.period!='last30']; s=''
    if drop and len(nl) and len(ol)>len(nl):
        cc,cd=ol.cost.values,ol.day.map(IX).values; m30=np.isin(L.ALL,L.L30); gone=ol[~ol.id.isin(nl.id)]; r=[]
        for _ in range(300): q=rng.choice(len(ol),len(nl),replace=False); r.append(dv(cc[q],cd[q])[m30].mean()-a[L.L30].mean())
        s=f"| refused {len(gone)}: {int((gone.cost>0).sum())} winners, avg {gone.cost.mean():+.2f}; random drop {np.median(r):+.1f}, beaten by {100*np.mean(np.array(r)>=l.mean()):.0f}%"
    print(f"{idea} {setting:>5} {bk:17} {f(ol)} -> {f(nl)} | day {l.mean():+.1f} odd {l[[d for d in L.L30 if d in odd]].mean():+.1f} even {l[[d for d in L.L30 if d not in odd]].mean():+.1f} w/o best {(l.sum()-l.max())/29:+.1f} | early {f(oe)} -> {f(ne)} {e.mean():+.1f} {s}")
X['id']=X.index
MODE=sys.argv[1]
if MODE!='tape':
  pass
if MODE=='rep':
 for idea,col,vs in((1,'excess',(2,4,6)),(2,'spread_pct',(.15,.25,.40)),(3,'pays',(3,5,8))):
     for v in vs:
        for b in BK:
            o=X[X.book==b]; keep=(o[col]>=v) if idea==3 else ~(o[col]>v); rep(idea,v,b,o,o[keep],True)
# rebuilds on the tape
def late(D,k,i,w): return D.ltp[k,i+w]>D.ltp[k,i]
res={}
def add(key,r,c): res.setdefault(key,[]).append((r.id,r.day,r.t_in,r.book,r.period,c))
Yr['id']=Yr.index; Yr['t_in']=Yr.s; Yr['book']='RANDOM40'; Yr['period']=np.where(Yr.day.isin(L.L30),'last30','early16')
free={}
PART=int(sys.argv[2]) if MODE=='tape' else 0
for d in (L.ALL[PART::2] if MODE=='tape' else []):
    D=B.day(d); P=C(D); rows=[(r,D.ix.get(B.key(r)),D.sec(r.t_in),D.sec(r.t_out),0) for r in X[X.day==d].sort_values('t_in').itertuples()]+[(r,r.k,r.s+1,None,1) for r in Yr[Yr.day==d].sort_values('s').itertuples()]
    for r,k,i,j,rnd in rows:
        if k is None or not D.ask[k,i]>0 or i>B.N-3000: continue
        s=1 if r.rr=='CE' else -1; fs=r.book.startswith('fade_switch') or False; bk=r.book
        if bk in FD: ex=lambda q,j=j:(net(D,k,q,max(j,q+1)),max(j,q+1))
        elif fs: ex=lambda q:nifx(D,k,q,s,12,12,180)
        else: ex=lambda q:nifx(D,k,q,s,12,12,10800,True)
        base,jb=ex(i); add('base',r,base)
        for w in(20,60,120):
            if late(D,k,i,w) and D.ask[k,i+w+1]>0 and (bk not in FD or i+w+1<j): add(('4',w),r,ex(i+w+1)[0])
        je=j if not rnd else jb; c0=net(D,k,i,je) if not rnd else base; add('base5',r,c0); path=(D.bid[k,i+1:je]/D.ask[k,i]-1)*100; up=np.nonzero(path>=1)[0]; up=up[0] if len(up) else 9e9
        for x in(3,5,7):
            q=np.nonzero(path<=-x)[0]; add(('5',x),r,net(D,k,i,i+q[0]+2) if len(q) and q[0]<up else c0)
        if fs or bk in FD or rnd:
            for x in(.5,1,2):
                p=D.ask[k,i]*(1-x/100); q=np.nonzero(D.ask[k,i+1:i+61]<=p)[0]
                if len(q) and (bk not in FD or i+1+q[0]<j):
                    t=i+1+q[0]; c,e=(ex if not rnd else (lambda q:nifx(D,k,q,s,12,12,180)))(t); add(('7',x),r,((1+(c+B.FEES)/100)*D.ask[k,t]/p-1)*100-B.FEES)
            if rnd: add('base7',r,nifx(D,k,i,s,12,12,180)[0])
        a,b2=P.atm(i,'CE'),P.atm(i,'PE')
        if a and b2:
            for T in(300,900,1800):
                if free.get((bk,d,T),-1)<=i and i+T<SEC(15,25): free[(bk,d,T)]=i+T; add(('6',T//60),r,(net(D,a[1],i,i+T)+net(D,b2[1],i,i+T))/2)
if MODE=='tape': pd.to_pickle(res,O+f'res{PART}.pkl'); print('done',len(res)); sys.exit()
for q in(0,1):
    for k,v in pd.read_pickle(O+f'res{q}.pkl').items(): res.setdefault(k,[]).extend(v)
tb={k:pd.DataFrame(v,columns='id day t_in book period cost'.split()) for k,v in res.items()}
for (k) in tb:
    if not isinstance(k,tuple): continue
    for b in BK+['RANDOM40']:
        o=tb['base5' if k[0]=='5' else 'base7' if (k[0]=='7' and b=='RANDOM40') else 'base']; o=o[o.book==b]; n=tb[k][tb[k].book==b]
        if len(n) or b!='RANDOM40' and k[0] in '45': rep(int(k[0]),k[1],b,o,n)
pd.DataFrame(LOG,columns='idea,setting,book,day,old_day_pct,new_day_pct,changed_trades'.split(',')).to_csv(O+'rules.csv',index=False); pd.to_pickle(tb,O+'tb.pkl')
