from lib import *
X=load(); acc=X.book.str.startswith(('conductor','trial')); X=X[~acc].reset_index(drop=True); U=X.drop_duplicates('trade').reset_index(drop=True); print('rows',len(X),'distinct',len(U))
S={'30':L.L30,'16':L.E16}
def one(n,t,m,ds,**k):
    if m.sum()>2: pr(n,judge(t,m,ds,luck=k.get('luck',200)))
    else: print(n,'refused',int(m.sum()))
sec=sys.argv[1]
if sec=='H':
    for b in ('apex_edge','spot_orb45','c20_9y'):
        for p,ds in S.items():
            t=X[(X.book==b)&X.day.isin(ds)]; e=(t.cost-t.costr); print(b,p,'n',len(t),'cost',round(t.cost.mean(),2),'raw record',round(t.costr.mean(),2),'1 s later',round(t.cost1.mean(),2),'off by >1.5:',(e.abs()>1.5).sum(),'table lower / higher',(e<-1.5).sum(),(e>1.5).sum(),'lost',(t.cost<=0).sum(),(t.costr<=0).sum(),'day',dday(t,ds).mean().round(2),dday(t,ds,'costr').mean().round(2))
    e=U.cost-U.costr; print('all distinct: mean error',round(e.mean(),3),'sd',round(e.std(),2),'>1.5',(e.abs()>1.5).mean().round(3),'raw missing',U.costr.isna().sum()); ex=U.exp; print('expiry / ordinary',round(e[ex].mean(),3),round(e[~ex].mean(),3)); 
    print('error against each fact (mean table minus record):'); 
    for n,m in (('z<-1.5',U.z<-1.5),('dl>0',(U.dl>0)&~ex),('over180>1.4 ord',(U.over180>1.4)&~ex),('over180>1.4 exp',(U.over180>1.4)&ex),('avg10>20 exp',(U.avg10>20)&ex),('up300>30 exp',(U.up300>30)&ex),('iv falling',U.div300<0),('iv_rise<-.06',U.iv_rise<-.06)): print(f'  {n:18} in {e[m].mean():+.3f} out {e[~m].mean():+.3f}  n {m.sum()}')
    print(X[X.book.isin(['apex_edge','spot_orb45'])&((X.cost-X.costr).abs()>1.5)][['day','book','a','cost','costr','cost1','slip_pct','z','dl','avg10','div300']].round(2).to_string())
if sec=='D':
    for ex in (False,True):
        for p,ds in S.items():
            t=U[(U.exp==ex)&U.day.isin(ds)].reset_index(drop=True)
            for c in (1,1.4,2,3): one(f"ALL distinct {'exp' if ex else 'ord'} {p} over180>{c}",t,t.over180>c,ds,luck=20)
            for c in (1,2): one(f"ALL distinct {'exp' if ex else 'ord'} {p} over60>{c}",t,t.over60>c,ds,luck=20)
    for p,ds in S.items():
        t=X[(X.book=='c20_9y')&~X.exp&X.day.isin(ds)].reset_index(drop=True)
        for c in (.7,1,1.2,1.4,1.6,2,3): one(f'c20_9y ord {p} >{c}',t,t.over180>c,ds,luck=500)
        for c in ('cost1','costr'): pr(f'c20_9y ord {p} >1.4 {c}',judge(t,t.over180>1.4,ds,c))
        for k in ('over60','over300','over600'): one(f'c20_9y ord {p} {k}>1.4',t,t[k]>1.4,ds)
    q=[]
    for (b),t in X[~X.exp].groupby('book'):
        t=t.reset_index(drop=True); m=t.over180>1.4; l=t.day.isin(L.L30)
        if (m&l).sum()>=10 and (~m&l).sum()>=10: q.append((b,int((m&l).sum()),t.cost[m&l].mean()-t.cost[~m&l].mean(),int((m&~l).sum()),t.cost[m&~l].mean()-t.cost[~m&~l].mean() if (m&~l).sum()>4 else np.nan))
    q=pd.DataFrame(q,columns='book n30 gap30 n16 gap16'.split()).round(2); print('books with 10+',len(q),'refused worse in 30:',(q.gap30<0).sum(),'; both periods known',q.gap16.notna().sum(),'worse in both',((q.gap30<0)&(q.gap16<0)).sum()); print(q.sort_values('gap30').to_string())
if sec=='F':
    for nm,f in (('avg10',(10,15,20,30,40)),('up300',(15,20,30,40))):
        for p,ds in S.items():
            t=U[U.exp&U.day.isin(ds)].reset_index(drop=True)
            for c in f: one(f'F ALL distinct expiry {p} {nm}>{c}',t,t[nm]>c,ds,luck=20)
    t=U[U.exp]; m=t.avg10>20; print(pd.concat([t[m].groupby('day').cost.agg(['size','mean',lambda v:(v<=0).sum()]),t[~m].groupby('day').cost.agg(['size','mean'])],axis=1).round(2)); m=t.up300>30; print(pd.concat([t[m].groupby('day').cost.agg(['size','mean']),t[~m].groupby('day').cost.agg(['size','mean'])],axis=1).round(2))
    # distinct BUYS: same option within 15 s counts once, day means
    v=t.sort_values(['day','strike','rr','a']).copy(); v['g']=((v.a-v.groupby(['day','strike','rr']).a.shift()).fillna(99)>15).cumsum(); w=v.groupby('g').agg(day=('day','first'),cost=('cost','mean'),avg10=('avg10','first'),ask1=('ask1','first'),up300=('up300','first'),mn=('minute','first')).reset_index(); print('distinct buying moments on expiry',len(w)); one('  moments avg10>20',w,w.avg10>20,L.ALL); one('  moments up300>30',w,w.up300>30,L.ALL)
    for lo,hi in ((0,50),(50,90),(90,1000)): z=w[(w.ask1>=lo)&(w.ask1<hi)].reset_index(drop=True); one(f'  moments, option {lo}-{hi} rupees, avg10>20',z,z.avg10>20,L.ALL)
    for b in ('apex_edge','c20_9y','spot_orb45','edge_breakout','random_entry','spot_dc12_t12','spot_ft_prem10','t28_gap','adv_expand'):
        for p,ds in S.items():
            t=X[(X.book==b)&X.exp&X.day.isin(ds)].reset_index(drop=True)
            if len(t)>4: one(f'F {b} {p} avg10>20 of {len(t)}',t,t.avg10>20,ds); one(f'F {b} {p} up300>30',t,t.up300>30,ds)
if sec=='G':
    for b in ('apex_edge','c20_9y','spot_orb45','orbfade','sq_expand','random_entry','spot_dc12_t12','spot_pb45','edge_bracket_only','t28_gap','t28_all','adv_expand','spot_ft_prem10','gap3_s0.4','futures_only','m1.5_s0.4'):
        for p,ds in S.items():
            t=X[(X.book==b)&X.day.isin(ds)].reset_index(drop=True)
            if len(t)>9: one(f'G {b} {p} refuse iv_rise>=-.06',t,(t.iv_rise>=-.06)&t.iv_rise.notna(),ds); one(f'G {b} {p} refuse own IV not falling',t,~(t.div300<0),ds)
    for ex in (False,True):
        for p,ds in S.items(): t=U[(U.exp==ex)&U.day.isin(ds)].reset_index(drop=True); one(f"G ALL {'exp' if ex else 'ord'} {p} iv_rise",t,(t.iv_rise>=-.06),ds,luck=20); one(f"G ALL {'exp' if ex else 'ord'} {p} own IV",t,~(t.div300<0),ds,luck=20)
    print('do the two readings agree',U[['iv_rise','div300']].corr('spearman').iloc[0,1].round(2))
