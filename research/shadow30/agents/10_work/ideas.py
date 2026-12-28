from sim import *
import json
M=pd.read_pickle(W+'M.pkl'); M['j']=[int(t) for t in M.t_in]; RNG=np.random.default_rng(10)
ALL=list(Q.L30); EA=list(Q.E16); RULES=[]; OUT=[]
def dl(x,ds):
    ix={d:i for i,d in enumerate(ds)}; k=x.day.map(ix).values if len(x) else np.array([],int); ok=~pd.isna(k)
    v=np.bincount(k[ok].astype(int),np.log1p(x.cost.values[ok]/100),len(ds)) if len(x) else np.zeros(len(ds))
    return pd.Series((np.exp(v)-1)*100,index=ds)
def two(old,new,ds):
    a,b=dl(old,ds),dl(new,ds); z=(b-a).values; m=np.array([z[RNG.integers(0,len(z),len(z))].mean() for _ in range(2000)])
    return a,b,z,m
import time; T0=time.time()
def add(idea,setting,book,old,new,chg,filt=False,extra=''):
    """old,new frames (day,t_in,cost); chg = frame of changed/added/dropped trades with day"""
    print('#',idea,setting,book,round(time.time()-T0,1),file=sys.stderr,flush=True); o3,n3=old[old.day.isin(ALL)],new[new.day.isin(ALL)]; oe,ne=old[old.day.isin(EA)],new[new.day.isin(EA)]
    a,b,z,m=two(o3,n3,ALL); ae,be,ze,_=two(oe,ne,EA); c=chg.groupby('day').size()
    for d in ALL: RULES.append((idea,setting,book,d,round(a[d],3),round(b[d],3),int(c.get(d,0))))
    r=dict(idea=idea,set=setting,book=book,n0=len(o3),avg0=o3.cost.mean(),n1=len(n3),avg1=n3.cost.mean() if len(n3) else 0,chg=int(chg.day.isin(ALL).sum()),cd=chg[chg.day.isin(ALL)].day.nunique(),lost0=int((o3.cost<=0).sum()),lost1=int((n3.cost<=0).sum()),
        gain=z.mean(),lo=np.percentile(m,5),hi=np.percentile(m,95),odd=z[::2].mean(),even=z[1::2].mean(),wobest=(z.sum()-z.max())/29,up=int((z>0).sum()),dn=int((z<0).sum()),early=ze.mean(),e_n0=len(oe),e_n1=len(ne),e_avg0=oe.cost.mean() if len(oe) else np.nan,e_avg1=ne.cost.mean() if len(ne) else np.nan)
    if filt:
        dr=o3[~o3.index.isin(n3.index)]; r['winners_lost']=int((dr.cost>0).sum()); r['losers_cut']=int((dr.cost<=0).sum()); k=len(dr)
        if k:
            di=o3.day.map({d:q for q,d in enumerate(ALL)}).values.astype(int); lg=np.log1p(o3.cost.values.astype(float)/100); av=a.values; g=[]
            for _ in range(400): p=RNG.permutation(len(lg))[k:]; g.append((((np.exp(np.bincount(di[p],lg[p],30))-1)*100)-av).mean())
            r['beats_random']=np.mean([z.mean()>x for x in g])
        dre=oe[~oe.index.isin(ne.index)]; r['e_dropped_avg']=dre.cost.mean() if len(dre) else np.nan; r['dropped_avg']=dr.cost.mean() if k else np.nan
    r['extra']=extra; OUT.append(r)
def merge(base,extra):
    """add extra trades, one position at a time, in time order; the first to come keeps the seat"""
    x=pd.concat([base.assign(src=0),extra.assign(src=1)]).sort_values(['day','t_in']); keep=[]; last={}
    for r in x.itertuples():
        if r.t_in>=last.get(r.day,0)+(0): keep.append(r.Index); last[r.day]=r.t_out
    y=x.loc[~x.index.duplicated()]; return y.loc[[i for i in dict.fromkeys(keep)]]
def bk(b): return M.loc[M.book==b,['day','book','episode','t_in','t_out','cost','strike','rr','d','fut_in','reason','trd','q_S','q_S_novol','q_regime','q_regime_dir','per']].copy()
okreg=lambda F:[isinstance(r,str) and r not in BLOCK and not(r in('DIRECTIONAL','BREAKOUT') and rd and rd!=d) for r,rd,d in zip(F.q_regime,F.q_regime_dir,F.d)]
A4,A5,AN,F,RE=bk(S4),bk(S5),bk(NV),bk(FO),bk('random_entry'); F['ok']=okreg(F)
ep4=set(zip(A4.day,A4.episode)); F['in4']=[(a,b) in ep4 for a,b in zip(F.day,F.episode)]
CTRLBK=[(A4,S4),(A5,S5),(AN,NV),(F,FO),(RE,'random_entry')]
# 1 trend
for th in (0,20,40):
    for x,n in CTRLBK: k=x[x.trd>=th]; add('1 trend',f'>={th}',n,x,k,x[~x.index.isin(k.index)],True)
# 2 lower coherence / 3 regime off
for lo in (.3,.2,0.):
    e=F[F.ok&~F.in4&(F.q_S>=lo)]; add('2 lower coherence',f'S>={lo}',S4,A4,merge(A4,e),e,extra='added avg L30 %.2f (%d) early %.2f (%d)'%(e[e.per=='L30'].cost.mean(),(e.per=='L30').sum(),e[e.per=='E16'].cost.mean(),(e.per=='E16').sum()))
for lo in (.4,.5,.6):
    e=F[~F.ok&~F.in4&(F.q_S_novol>=lo)&F.q_regime.notna()]; add('3 no regime gate',f'S_novol>={lo}',S4,A4,merge(A4,e),e,extra='added avg L30 %.2f (%d) early %.2f (%d)'%(e[e.per=='L30'].cost.mean(),(e.per=='L30').sum(),e[e.per=='E16'].cost.mean(),(e.per=='E16').sum()))
# 4 novol + trend against S5
for th in (0,20,40):
    n=AN[AN.trd>=th]; k5=set(zip(A5.day,A5.episode)); ad=n[[ (a,b) not in k5 for a,b in zip(n.day,n.episode)]]
    add('4 no volume test + trend',f'>={th}',S5,A5,n,ad,extra='new trades avg L30 %.2f (%d) early %.2f (%d)'%(ad[ad.per=='L30'].cost.mean(),(ad.per=='L30').sum(),ad[ad.per=='E16'].cost.mean(),(ad.per=='E16').sum()))
# 5-8 replays
def rep(x,rule,wait=0):
    R=[]
    for r in x.sort_values('day').itertuples():
        D=day(r.day); i=int(r.t_in-D['t_open']); key=f"a|b|c|{r.strike}|{r.rr}"
        tv=int(r.t_out-D['t_open'])-1 if 'VOID' in r.reason else None
        if not 0<=i<22000: continue
        f0=r.fut_in
        if wait:
            i2=i+wait; ft=D['f'][i2]
            if not (np.isfinite(ft) and (ft-f0)*r.d>=0) or (tv and tv<=i2): R.append((r.Index,r.day,r.t_in,np.nan,0,'SKIP',0)); continue
            i=i2; f0=ft
        p=play(r.day,key,r.d,i,rule,tv,None,f0)
        if p is None or not np.isfinite(p[0]) or p[0]<-95: continue
        R.append((r.Index,r.day,D['t_open']+i,p[0],D['t_open']+p[1],p[2],p[3]))
    return pd.DataFrame(R,columns='ix day t_in cost t_out why best'.split()).set_index('ix')
for x,n in CTRLBK:
    base=rep(x,'12/12'); base=base[base.cost.notna()]
    for idea,rules in (('5 exit shape',('12/20','12/6','half')),('6 no follow-through',('nft60','nft120','nft180'))):
        for ru in rules:
            y=rep(x,ru); ii=base.index.intersection(y.index); o,w=base.loc[ii],y.loc[ii]; c=o[(o.cost-w.cost).abs()>.01]
            wl=int(((o.cost>0)&(w.cost<=0)).sum()); add(idea,ru,n,o,w,c,extra=f'winners turned to losers {wl}, losers turned to winners {int(((o.cost<=0)&(w.cost>0)).sum())}')
    for w in (15,30,60):
        y=rep(x,'12/12',w); ii=base.index.intersection(y.index); o,y=base.loc[ii],y.loc[ii]; sk=y.cost.isna(); y2=y[~sk]
        add('8 wait to hold',f'{w}s',n,o,y2,o,extra=f'skipped {int(sk.sum())} (they made {o[sk].cost.mean():.2f}); taken: old {o[~sk].cost.mean():.2f} new {y2.cost.mean():.2f}')
    # 7 buy again
    for mins in (5,10,20):
        R=[]
        for r in base[base.why=='TRAIL'].join(x[['strike','rr','d','fut_in']]).itertuples():
            D=day(r.day); f=D['f']; i=int(r.t_out-D['t_open']); hi=r.fut_in+r.best*r.d
            for k in range(i+1,min(i+mins*60,(15*60+20-555)*60)):
                if np.isfinite(f[k]) and (f[k]-hi)*r.d>0:
                    p=play(r.day,f"a|b|c|{r.strike}|{r.rr}",r.d,k+1,'12/12')
                    if p and np.isfinite(p[0]) and p[0]>-95: R.append((r.Index+100000,r.day,D['t_open']+k+1,p[0],D['t_open']+p[1],p[2],p[3]))
                    break
        e=pd.DataFrame(R,columns='ix day t_in cost t_out why best'.split()).set_index('ix'); 
        add('7 buy again',f'{mins}min',n,base,merge(base,e),e,extra='added avg L30 %.2f (%d) early %.2f (%d)'%(e[e.day.isin(ALL)].cost.mean(),e.day.isin(ALL).sum(),e[e.day.isin(EA)].cost.mean(),e.day.isin(EA).sum()))
pd.DataFrame(RULES,columns='idea setting book day old_day_pct new_day_pct changed_trades'.split()).to_csv(W+'rules.csv',index=False)
O=pd.DataFrame(OUT); O.to_csv(W+'ideas_out.csv',index=False)
print(O.drop(columns='extra').round(2).to_string()); print(O[O.extra!=''][['idea','set','book','extra']].to_string(max_colwidth=130))
