import numpy as np,pandas as pd,sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']; import bench30 as Q
W='D:/ApexOptions/research/loss30/agents/12_work/'; D=pd.read_pickle(W+'e.pkl'); rng=np.random.default_rng(1)
D['per']=np.where(D.day.isin(Q.L30),'L','E'); O=Q.L30[::2]; V=Q.L30[1::2]
# causal speed cut, from the same book's own earlier real/rebuilt trades
for q in(.5,.2,.1):
    D[f'sp{q}']=False
    for b,g in D[D.rnd==0].groupby('book'):
        for d in g.day.unique():
            v=g.speed[g.day<d]
            if len(v)>=5: m=(D.day==d)&(D.book==b); D.loc[m,f'sp{q}']=D.speed[m]>=v.quantile(1-q)
# idea 8
for t in(5,10,20):
    D[f'sw{t}']=True
    for k,g in D.sort_values('i').groupby(['day','book','rnd']):
        last={}
        for r in g[['i','io','dir','base']].itertuples():
            if r.dir in last and r.i-last[r.dir]<t*60: D.at[r.Index,f'sw{t}']=False; continue
            if r.base<=0: last[r.dir]=r.io
S=[('1 limit',q,D[f'lim{q}'].notna(),D[f'lim{q}'],0) for q in(.25,.5,1.)]+[('2 overpaid',q,~(D.over60>q),D.base,0) for q in(.25,.5,1.)]+[('3 trapped',t,D.get(f'trap{t}').notna(),D[f'trap{t}'],1) for t in(60,120,180)]
S+=[('4 opp exit',n,D.base.notna(),D['x'+n],2) for n in('bl','flow','any')]+[('5 dead',t,D.base.notna(),D[f'dead{t}'],2) for t in(20,40,60)]+[('6 fast',q,D[f'sp{q}'],D.base,0) for q in(.5,.2,.1)]+[('8 swing',t,D[f'sw{t}'],D.base,0) for t in(5,10,20)]
day=lambda i,v,dd:pd.Series(v.values/100+1).groupby(dd.values).prod()*100-100
rows=[];T=[]
D['grp']='all8'
G=[('ALL',D[D.book!='n01_ctl_price_ind'].index)]+[(b,g.index) for b,g in D.groupby('book')]
for idea,s,keep,new,typ in S:
    for b,ix in G:
        X=D.loc[ix]; K=keep.loc[ix]; N=new.loc[ix]; o=dict(idea=idea,set=s,book=b)
        for p in 'LE':
            A=(X.per==p)&(X.rnd==0); C=(X.per==p)&(X.rnd>0); a=N[A&K]; c=N[C&K]
            o.update({p+'n':len(a),p+'base':X.base[A].mean(),p+'new':a.mean(),p+'lost':(a<=0).mean()*100,p+'rnd':c.mean(),p+'rbase':X.base[C].mean()})
            if p=='L':
                o['odd'],o['even']=[N[A&K&X.day.isin(z)].mean() for z in(O,V)]; dd=X.day[A&K]; o['nd']=dd.nunique()
                g=a.groupby(dd).agg(['sum','size']); 
                if len(g)>3:
                    r=rng.integers(0,len(g),(1000,len(g))); m=g['sum'].values[r].sum(1)/g['size'].values[r].sum(1); o['lo'],o['hi']=np.percentile(m,[5,95]); best=g['sum'].idxmax(); o['nobest']=a[dd!=best].mean()
                w=(X.base>0)&A; o['win_lost']=int((w&(~K if typ==0 else (N<=0))).sum()) if typ!=1 else 0; o['los_saved']=int((A&(X.base<=0)&(~K if typ==0 else (N>0))).sum()) if typ!=1 else 0
                if typ==0: o['dropped']=X.base[A&~K].mean()
                o['chg']=int((A&~K).sum()) if typ==0 else int((A&K).sum()) if typ==1 else int((A&((N-X.base).abs()>1e-9)).sum())
        T.append(o)
        if b!='ALL':
            A=X.rnd==0; od=day(0,X.base[A],X.day[A]); 
            nv=pd.concat([X.base[A],N[A&K]]) if typ==1 else N[A&K]; nd=pd.concat([X.day[A],X.day[A&K]]) if typ==1 else X.day[A&K]; nw=day(0,nv,nd).reindex(od.index).fillna(0)
            ch=(~K[A] if typ==0 else K[A] if typ==1 else (N-X.base)[A].abs()>1e-9).groupby(X.day[A]).sum()
            rows+=[(idea,s,b,d,round(od[d],2),round(nw[d],2),int(ch[d])) for d in od.index]
T=pd.DataFrame(T); T.to_pickle(W+'j.pkl'); pd.DataFrame(rows,columns='idea setting book day old_day_pct new_day_pct changed_trades'.split()).to_csv(W+'rules.csv',index=False)
pd.set_option('display.width',260,'display.max_columns',60,'display.max_rows',400)
c='idea set book Ln nd Lbase Lnew lo hi nobest odd even Lrnd Lrbase dropped win_lost los_saved chg En Ebase Enew Ernd'.split()
print(T[T.book=='ALL'][c].round(2).to_string(index=False)); print(T[(T.book!='ALL')&(T.Lnew-T.Lbase>.25)&(T.odd>T.Lbase)&(T.even>T.Lbase)][c].round(2).to_string(index=False))
