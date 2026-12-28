# F with power: every 2 minutes, both sides, on every expiry day of the two years (minute bars) and on the 9 taped ones (real quotes)
from lib import *
import sqlite3
src=open(W+'y1.py').read(); ns={}; exec(src[src.index('def runx'):src.index("days=sorted(T)")],{'np':np},ns); runx=ns['runx']
if sys.argv[1]=='two':
    con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True); EX=[d for d,e in con.execute("select day,expiry from expiries order by day") if d==e and '2024-11-14'<=d<'2026-10-17']; R=[]
    ffl=lambda a:pd.DataFrame(a).ffill().bfill().to_numpy(); mi=lambda ts:int(ts[11:13])*60+int(ts[14:16])-555
    for d in EX:
        sb=np.full((375,4),np.nan)
        for ts,*v in con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(d+" 09:15",d+" 15:30")):
            if 0<=mi(ts)<375: sb[mi(ts)]=v
        if np.isfinite(sb[:,3]).sum()<300: continue
        sb=ffl(sb); A={}
        for ts,k,r,*v in con.execute("select ts,strike,right,o,h,l,c from bars where kind='opt' and expiry=? and interval='1minute' and ts between ? and ?",(d,d+" 09:15",d+" 15:30")):
            if 0<=mi(ts)<375: A.setdefault((k,1 if r=='call' else -1),np.full((375,4),np.nan))[mi(ts)]=v
        A={k:ffl(a) for k,a in A.items() if np.isfinite(a[:,3]).sum()>200}
        for m in range(16,326,2):
            for s in (1,-1):
                o=A.get((float(round(sb[m-1,3]/50)*50-s*50),s))
                if o is None or not o[m,0]>=20: continue
                a,_=runx(o,sb,m,s,'br'); b,_=runx(o,sb,m,s,'e'); C=o[:,3]; e10=o[min(m+10,374),0]/o[m,0]-1
                R.append((d,m,s,o[m,0],(C[m-1]/C[m-10:m].mean()-1)*100,(C[m-1]/C[m-6]-1)*100,100*a-.51,100*b-.51,100*e10-.51,(sb[m-1,3]-sb[m-11:m,3].mean())*s))
    R=pd.DataFrame(R,columns='day m s px avg10 up300 cost lead ten n10'.split())
else:
    R=[]; ff=lambda a:pd.Series(a).ffill().to_numpy()
    for d in L.ALL:
        D=L.B.day(d); ex=min(k.split('|')[2] for k in D.keys if 'OPT' in k and k.split('|')[2]>=d)
        if ex!=d: continue
        sp=ff(D.spot); M={}
        def get(k):
            if k not in M: j=D.ix[k]; M[k]=(ff(D.bid[j]),ff(D.ask[j]))
            return M[k]
        for i in range(1860,20400,60):
            for s in (1,-1):
                k=f"NIFTY|OPT|{ex}|{int(round(sp[i]/50)*50-s*50)}|{'CE' if s>0 else 'PE'}"
                if k not in D.ix: continue
                b,a=get(k); mid=(a+b)/2
                if not mid[i]>=20 or not np.isfinite(mid[i-300]): continue
                e=a[i+1]; w=mid[i+2:i+1801]; h=np.flatnonzero((w>=e*1.2)|(w<=e*.9)); j=i+3+(h[0] if len(h) else len(w)-1); R.append((d,(i-900)//60,s,e,(mid[i]/np.nanmean(mid[i-600:i])-1)*100,(mid[i]/mid[i-300]-1)*100,(b[j]/e-1)*100-.3,np.nan,(b[i+601]/e-1)*100-.3,(sp[i]-np.nanmean(sp[i-600:i]))*s))
    R=pd.DataFrame(R,columns='day m s px avg10 up300 cost lead ten n10'.split())
R.to_pickle(W+f'g_{sys.argv[1]}.pkl'); R=R[np.isfinite(R.avg10)&np.isfinite(R.cost)&np.isfinite(R.ten)].reset_index(drop=True); ds=sorted(R.day.unique()); H=ds[len(ds)//2]; print(sys.argv[1],'days',len(ds),'random buys',len(R),'avg',R.cost.mean().round(2))
def show(n,T,m,c='cost'):
    m=np.asarray(m); 
    if m.sum()<20: print(n,'too few',m.sum()); return
    v=T[c]; h=(T.day<H).to_numpy(); print(f"{n:44} in {m.sum():5} on {T.day[m].nunique():3} days avg {v[m].mean():+.2f} lost {100*(v[m]<=0).mean():.0f}% | out {v[~m].mean():+.2f} lost {100*(v[~m]<=0).mean():.0f}% | gap",tuple(map(float,gap(T.reset_index(drop=True),m,c))),'halves',round(v[m&h].mean()-v[~m&h].mean(),2),round(v[m&~h].mean()-v[~m&~h].mean(),2))
for c in ('cost','ten')+(('lead',) if sys.argv[1]=='two' else ()):
    for n,f in (('avg10',(10,15,20,30,40)),('up300',(15,20,30,40))):
        for x in f: show(f'{c} {n}>{x}',R,R[n]>x,c)
print('same price band / time band'); 
for lo,hi in ((20,50),(50,90),(90,2000)): T=R[(R.px>=lo)&(R.px<hi)].reset_index(drop=True); show(f'price {lo}-{hi} avg10>20',T,T.avg10>20)
for lo,hi in ((0,135),(135,255),(255,375)): T=R[(R.m>=lo)&(R.m<hi)].reset_index(drop=True); show(f'minute {lo}-{hi} avg10>20',T,T.avg10>20)
z=R.assign(b=pd.qcut(R.px,8,labels=False)*10+pd.cut(R.m,[0,75,135,195,255,315,375],labels=False)); z['adj']=z.cost-z.groupby('b').cost.transform('mean'); show('after removing price x time band averages',z,z.avg10>20,'adj'); show('   same, up300>30',z,z.up300>30,'adj')
x=R[(R.avg10>10)]; print('Nifty side only: same Nifty push without the option rise'); T=R[R.n10>R.n10[R.avg10>20].median()*.7].reset_index(drop=True); show('strong Nifty push only: avg10>20',T,T.avg10>20)
print('by day, avg10>20 (share of days where in < out):',round(np.mean([g.cost[g.avg10>20].mean()<g.cost[g.avg10<=20].mean() for _,g in R.groupby('day') if (g.avg10>20).sum()>2]),2))
