from lib import *
sys.path.insert(0,'D:/ApexOptions/research/shadow30/agents/17_work')
X=load(); P=X[X.book=='apex_edge'].sort_values('t_in').reset_index(drop=True)
G=X[X.book=='edge_gate_only']
# orb_right legs with their other prices
rows=[]
for d in L.ALL:
    D=L.B.day(d); ex=min(k.split('|')[2] for k in D.keys if 'OPT' in k and k.split('|')[2]>=d); ff=lambda a:pd.Series(a).ffill().to_numpy()
    for r in L.legs('orb_right',d):
        k=D.ix.get(f"NIFTY|OPT|{ex}|{int(r['strike'])}|{r['rr']}"); c1=(ff(D.bid[k])[r['z']+1]/ff(D.ask[k])[r['a']+1]-1)*100-.3 if k is not None else r['cost']; rows.append((d,r['a'],r['z'],r['rr'],r['cost'],c1))
O=pd.DataFrame(rows,columns='day a z_ rr cost cost1'.split()); O['book']='orb'; O['costr']=O.cost
def walk(d,key,b):   # apex_edge's own exits: +20 / -10 % of the last price at the buy, 30 min, 15:00; sold one second later
    D=L.B.day(d); k=D.ix[key]; f=lambda a:pd.Series(a).ffill().to_numpy(); Lp,Bi,As=f(D.ltp[k]),f(D.bid[k]),f(D.ask[k]); e=Lp[b]; end=min(b+1800,21600); w=Lp[b+1:end]; h=np.flatnonzero((w>=e*1.2)|(w<=e*.9)); j=b+1+(h[0] if len(h) else len(w)); return (Bi[j+1]/As[b]-1)*100-.3,j+1
def freed(P,m):      # refused trades leave the BOOK free: signals of the twin entry (edge_gate_only) that the refused trade had blocked are taken with apex_edge's exits
    add=[]
    K=P[~m]
    for r in P[m].itertuples():
        g=G[(G.day==r.day)&(G.a>r.a)&(G.a<r.z_)]; 
        for q in g.itertuples():
            if ((P.day==r.day)&((P.a-q.a).abs()<=3)).any(): continue
            c,z=walk(r.day,f"NIFTY|OPT|{q.expiry}|{int(q.strike)}|{q.rr}",q.a); add.append(dict(day=r.day,a=q.a,z_=z,rr=q.rr,cost=c,cost1=c,costr=c,book='added',z=q.z,dl=q.dl))
    return pd.DataFrame(add)
def acct(A,days,c='cost'):
    A=A.assign(pri=(A.book=='orb').astype(int)).sort_values(['day','a','pri']); R=[]; n=[]
    free=-1; day=None
    for r in zip(A.day,A.a,A.z_,A[c],A.book):
        if r[0]!=day: day,free=r[0],-1
        if r[1]<free: continue
        n.append(r); free=r[2]
    T=pd.DataFrame(n,columns=['day','a','z_','cost','book']); return T,dday(T,days)
def pair(nm,m,ds):
    base=pd.concat([P.assign(book='apex'),O]); base=base[base.day.isin(ds)]; new=pd.concat([P[~m].assign(book='apex'),O]); new=new[new.day.isin(ds)]; ad=freed(P[P.day.isin(ds)],m[P.day.isin(ds)])
    for c in ('cost','cost1','costr'):
        t0,a=acct(base,ds,c); t1,b=acct(new,ds,c); z=b-a; print(f'{nm:26} pair {c:5}: trades {len(t0)}>{len(t1)} lost {(t0.cost<=0).sum()}>{(t1.cost<=0).sum()} losing days {(a<0).sum()}>{(b<0).sum()} day {a.mean():+.2f}>{b.mean():+.2f} gain {z.mean():+.2f} {ci(z)} odd {z[::2].mean():+.2f} even {z[1::2].mean():+.2f} nobest {(z.sum()-z.max())/(len(z)-1):+.2f}  lakh {np.prod(1+a/100):.2f}>{np.prod(1+b/100):.2f}')
    if len(ad): t2,b=acct(pd.concat([new,ad]),ds); z=b-a; print(f'{"":26} book freed too: {len(ad)} added, avg {ad.cost.mean():+.2f}, lost {(ad.cost<=0).sum()}; day {b.mean():+.2f} gain {(b-acct(base,ds)[1]).mean():+.2f} losing days {(b<0).sum()}')
    else: print(' '*26,'book freed too: nothing to add')
if __name__=='__main__':
    print('copy of the exits on the real 99:',np.round(np.mean([walk(r.day,f"NIFTY|OPT|{r.expiry}|{int(r.strike)}|{r.rr}",r.a)[0] for r in P.itertuples()]),2),'real',P.cost.mean().round(2))
    A=P.z<-1.5; Bm=(P.dl>0)&~P.exp; Bx=(P.dl>0)
    print('expiry rows of B: on expiry days the book buys breakouts; with a level reading',(P.exp&P.dl.notna()).sum(),'of',P.exp.sum(),'; ordinary',((~P.exp)&P.dl.notna()).sum(),'of',(~P.exp).sum())
    for nm,ds in (('last30',L.L30),('early16',L.E16)):
        T=P[P.day.isin(ds)].reset_index(drop=True)
        for c in (-3,-1,0,.5,1,3): pr(f'B {nm} dearer>{c}',judge(T,((T.dl>c)&~T.exp),ds,pool=~T.exp))
        for c in ('cost1','costr'): pr(f'B {nm} >0 {c}',judge(T,((T.dl>0)&~T.exp),ds,c,pool=~T.exp))
        for n,m in (('A or B',(T.z<-1.5)|((T.dl>0)&~T.exp)),('A and B',(T.z<-1.5)&((T.dl>0)&~T.exp)),('A only',(T.z<-1.5)&~((T.dl>0)&~T.exp)),('B only',~(T.z<-1.5)&((T.dl>0)&~T.exp))): pr(f'C {nm} {n}',judge(T,m,ds))
        for n,m in (('A',A),('B',Bm),('A or B',A|Bm)): pair(f'{nm} {n}',m,ds)
    print('B since: 25 Dec (rule written last night, no trades since)')
    print('\nB, sisters and random, 46 days, ordinary days')
    for b in ('edge_bracket_only','spot_pb45','edge_gate_only','edge_gate_trail','t28_gap','t28_all','spot_dual','c20_9y','spot_dc12_t12','spot_orb45','random_entry'):
        for nm,ds in (('30',L.L30),('16',L.E16)):
            t=X[(X.book==b)&X.dl.notna()&~X.exp&X.day.isin(ds)].reset_index(drop=True)
            if len(t)>9: pr(b+' '+nm,judge(t,t.dl>0,ds,luck=300))
    print('link between A and B: both',(A&Bm).sum(),'A',A.sum(),'B',Bm.sum(),'corr z,dl',P[['z','dl']].corr().iloc[0,1].round(2))
