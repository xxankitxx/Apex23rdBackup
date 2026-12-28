# matched control for the leads: same days, same number of signals, same sides, random times (30 draws). And resampled ranges.
import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
src=open('rules.py').read(); a=src.index('def first'); b=src.index('for day in B.days()'); 
import bench30 as Q,bench as B,numpy as np,pandas as pd
LAST=(15*60+25-540)*60; OUT=[]; rng=np.random.default_rng(77)
i0=src.index('def add'); exec(src[i0:b])
A=pd.read_pickle('ALL.pkl'); A=A[A.day.isin(Q.L30)]; O=pd.read_pickle('out.pkl'); O=O[O.day.isin(Q.L30)]
LE=[('p05_adaptive','1 HOLD','5min',5),('p05_adaptive','1 HOLD','15min',15),('p05_adaptive','1 HOLD','30min',30),('p02_top1','1 HOLD','5min',5),('p02_top1','1 HOLD','15min',15),('p02_clock','1 HOLD','15min',15),('s03_recruit','1 HOLD','15min',15),('s01_ctl_cash','8 RUN','20',0),('s01_ctl_sfut','8 RUN','20',0),('s01_ctl_cash','Q3 same exit 12/10','120s',-1),('s01_ctl_sfut','Q3 same exit 12/10','120s',-1),('s01_transmit','Q3 same exit 12/10','120s',-1)]
NR=20
for day in Q.L30:
    D=B.day(day); g=A[A.day==day]; exp=min(k.split('|')[2] for k in D.keys if '|OPT|' in k); C={1:[],-1:[]}
    for k in D.keys:
        p=k.split('|')
        if len(p)==5 and p[2]==exp: C[1 if p[4]=='CE' else -1].append((float(p[3]),D.ix[k]))
    for bk,idea,st,m in LE:
        r=g[g.book==bk]; n=len(r)
        if not n: continue
        lo,hi=D.sec(r.t_in.min()),D.sec(r.t_in.max())+1; lo=min(lo,hi-600)
        ex=(lambda k,i,sd:hold(D,k,i,m*60)) if m>0 else (lambda k,i,sd:run(D,k,i,sd,20)) if m==0 else (lambda k,i,sd:own(D,k,i,sd,120))
        for q in range(NR):
            t=np.sort(rng.integers(lo,hi,n)); s=rng.permutation(r.side.values); en=[]
            for i,sd in zip(t,s):
                c=[x for x in C[sd] if D.ask[x[1],i]>0 and D.bid[x[1],i]>0]
                if c: x=min(c,key=lambda x:abs(x[0]-D.spot[i])); en.append((int(i),x[1],int(sd)))
            seq(D,idea,st,f'{bk}#{q}',en,ex)
R=pd.DataFrame(OUT,columns='idea setting book day t_in t_out cost mid peak_bid'.split()); R.to_pickle('lead.pkl')
for bk,idea,st,m in LE:
    x=O[(O.book==bk)&(O.idea==idea)&(O.setting==st)]; g=x.groupby('day').cost.agg(['sum','size']); s,n=g['sum'].values,g['size'].values
    z=[(lambda i:s[i].sum()/n[i].sum())(rng.integers(0,len(s),len(s))) for _ in range(2000)]
    c=R[(R.idea==idea)&(R.setting==st)&R.book.str.startswith(bk+'#')]; cm=c.groupby('book').cost.mean()
    y=x.sort_values('cost'); bd=g['sum'].idxmax(); xx=x[x.day!=bd]
    print(f"{bk:13} {idea} {st}: n {len(x)} avg {x.cost.mean():+.2f} ({np.percentile(z,5):+.2f} to {np.percentile(z,95):+.2f}) lost {(x.cost<=0).sum()} no best day {xx.cost.mean():+.2f} ({bd}) no best 5 trades {y.cost[:-5].mean():+.2f} | random times same sides {c.cost.mean():+.2f}, draws as good {(cm>=x.cost.mean()).mean():.2f} | sides CE {x.merge(A[['day','book','t_in','rr']].assign(sec=lambda v:(v.t_in).astype(int)),how='left',left_on=['day','book','t_in'],right_on=['day','book','sec']).groupby('rr').cost.agg(['size','mean']).round(2).to_dict('index')}")
