from lib import *; import lib
F=pd.read_pickle('fs.pkl'); Y=pd.read_pickle('yard.pkl'); L=set(Q.L30)
def v(x,col): z=x[x[col].notna()].copy(); z['cost']=z[col]; return z
def two(idea,setting,b,old,new):
    log(idea,setting,b,old,new)
    for nm,f in(('30',lambda x:x[x.day.isin(L)]),('early',lambda x:x[~x.day.isin(L)])):
        o,n=f(old),f(new)
        if len(o) and len(n): print(f'{idea} {setting} {b} [{nm}]',J(o,n))
def randdrop(old,keepn,reps=300,seed=3):
    r=np.random.default_rng(seed); o=old[old.day.isin(L)]; a=Q.daily(o); m=[]
    for _ in range(reps):
        s=o.iloc[np.sort(r.choice(len(o),keepn,replace=False))]; m.append((Q.daily(s).reindex(Q.L30).fillna(0)-a.reindex(Q.L30).fillna(0)).mean())
    return np.percentile(m,[5,50,95]).round(2)
print('REBUILD CHECK rec against same-side rebuild'); print(F.groupby('book')[['rec','same','other','rand']].mean().round(2)); print(F[F.day.isin(L)].groupby('book')[['rec','same','other','rand']].mean().round(2)); print(F.groupby('book')[['rec','same']].corr().iloc[0::2,1].round(2).to_dict())
print('Random table, 30 then early'); print(Y[Y.day.isin(L)].drop(columns=['day','rr']).mean().round(2).to_dict(),Y[~Y.day.isin(L)].drop(columns=['day','rr']).mean().round(2).to_dict())
for b in F.book.unique():
    x=F[(F.book==b)]; two('4 other side','other',b,v(x,'same'),v(x,'other'))
for b in('fade_switch','fade_switch_r002'):
    x=F[F.book==b].copy(); x['fade']=np.where(x.ep=='FADE',x.same,x.other); x['follow']=np.where(x.ep=='FOLLOW',x.same,x.other)
    two('4 other side','always fade',b,v(x,'same'),v(x,'fade')); two('4 other side','always follow',b,v(x,'same'),v(x,'follow'))
    for a,z in x.groupby([x.ep,x.dte==0]): print('   ',b,a,len(z),'same %.2f other %.2f | wide24 %.2f o %.2f | wide36 %.2f o %.2f'%tuple(z[k].mean() for k in('same','other','w24','ow24','w36','ow36')))
    for w in('w24','w36'):
        keep=[]
        for d,g in x[x[w].notna()].sort_values('t_in').groupby('day'):
            fr=-1
            for r in g.itertuples():
                if r.i>=fr: keep.append(r.Index); fr=getattr(r,'j'+w)+60
        two('5 wider bracket',w,b,v(x,'same'),v(x.loc[keep],w)); z=x.loc[keep]; print('     mean per half: odd-even day', {k:round(q[w].mean(),2) for k,q in z.groupby(z.day.isin(sorted(L)[::2]))})
    x['r15']=x.why.str.extract(r'move ([+-][\d.]+)')[0].astype(float).abs()
    for t in(15,20):
        n=v(x[x.r15>=t],'rec'); o=v(x,'rec'); two('6 bigger jump',f'{t}',b,o,n); print('     random drop same number (day gain 5/50/95):',randdrop(o,int(n.day.isin(L).sum())),'winners lost',int(((x.r15<t)&(x.rec>0)&x.day.isin(L)).sum()),'losers dropped',int(((x.r15<t)&(x.rec<=0)&x.day.isin(L)).sum()), 'dropped avg',round(x[(x.r15<t)&x.day.isin(L)].rec.mean(),2))
OK=('DIRECTIONAL','BREAKOUT')
for b in('futures_only','premium_momentum','random_entry'):
    x=F[F.book==b]; n=v(x[x.regime.isin(OK)&(x.m5>0)],'rec'); o=v(x,'rec'); two('3 same gate','partner check',b,o,n); q=o[o.day.isin(L)]; kn=n[n.day.isin(L)]
    print('     kept avg',round(kn.cost.mean(),2),'refused avg',round(q[~q.index.isin(kn.index)].cost.mean(),2),'random drop',randdrop(o,len(kn)),'winners lost',int((q[~q.index.isin(kn.index)].cost>0).sum()))
flush('rules_fs.csv')
