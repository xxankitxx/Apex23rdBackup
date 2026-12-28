from simx import *
pd.set_option('display.width',250); pd.set_option('display.max_columns',40)
T=pd.read_pickle('T.pkl'); S=pd.read_pickle('s1.pkl'); odd=set(Q.L30[::2]); od=lambda x:x.day.isin(odd)
W=S.pivot(index='n',columns='set',values='net'); J=T.set_index('n').join(W,rsuffix='_s')
EXS=['base','ts','mh15','tt8','st20','cushion','tt8+mh15','tt8+ts','tt8+mh15+ts']
print('=== same entries: every t28_gap trade, all exits rebuilt (cost %)')
g=J[J.book=='t28_gap']
rows=[]
for nm in EXS:
    r=dict(set=nm)
    for lab,x in (('30s',g[g.per=='T']),('pb',g[(g.per=='T')&(g.kind=='pb')]),('ret',g[(g.per=='T')&(g.kind=='ret')]),('odd',g[(g.per=='T')&od(g)]),('even',g[(g.per=='T')&~od(g)]),('pb_odd',g[(g.per=='T')&(g.kind=='pb')&od(g)]),('pb_even',g[(g.per=='T')&(g.kind=='pb')&~od(g)]),('early',g[g.per=='E']),('pb_early',g[(g.per=='E')&(g.kind=='pb')])): r[lab]=round(x[nm].mean(),2)
    x=g[g.per=='T']; r['lost']=int((x[nm]<=0).sum()); r['n']=len(x); r['dvb']=round((x[nm]-x['base']).mean(),2); r['w2l']=int(((x.base>0)&(x[nm]<=0)).sum()); r['l2w']=int(((x.base<=0)&(x[nm]>0)).sum()); 
    dd=(x[nm]-x['base']).groupby(x.day).sum(); r['dw/o best day']=round((dd.sum()-dd.max())/len(x),2); rows.append(r)
R=pd.DataFrame(rows); print(R.to_string()); print('rank corr odd/even all',R.odd.corr(R.even,method='spearman').round(2),'pb',R.pb_odd.corr(R.pb_even,method='spearman').round(2),' 30/early',R['30s'].corr(R.early,method='spearman').round(2),'pb',R.pb.corr(R.pb_early,method='spearman').round(2))
print('=== live pairs: same contract bought within 3 s in both books (30 sessions)')
L=T[T.per=='T']; a=L[L.book=='t28_gap']
for b in ['t28_ts','t28_mh15','t28_tt8','t28_st20','t28_fill','t28_ivfall','t28_bidpile']:
    y=L[L.book==b].copy(); y['k']=y.t_in.round(-1); m=a.merge(y,on=['day','rr','strike'],suffixes=('','_b')); m=m[(m.t_in-m.t_in_b).abs()<=3]; df=m.cost_b-m.cost; o=od(m); c=df[df.abs()>.3]
    print(b,'pairs',len(m),'differ',len(c),'gap',m.cost.mean().__round__(2),'it',m.cost_b.mean().__round__(2),'diff',df.mean().__round__(2),'odd',df[o].mean().__round__(2),'even',df[~o].mean().__round__(2),'better',(c>0).sum(),'worse',(c<0).sum(),'| only in it',len(y)-m.t_in_b.nunique(),y[~y.t_in.isin(m.t_in_b)].cost.mean().__round__(2),'| only in gap',len(a)-m.t_in.nunique(),a[~a.t_in.isin(m.t_in)].cost.mean().__round__(2))
print('=== fillers'); FC=['f10/7','f10/7c','f15/7','f15/7c','f20/10','f20/10c','ftrail','w3','w5','w8']
for b in ['t28_fill','t28_core_fill','t28_d46_fill']:
    for p in 'TE':
        x=J[(J.book==b)&(J.kind=='fill')&(J.per==p)]; 
        for nm in FC:
            if nm in x and x[nm].notna().any(): v=x[nm]; print(b,p,nm,'n',v.notna().sum(),'mean',v.mean().__round__(2),'same trades old',x.cost[v.notna()].mean().__round__(2),'skipped old',x.cost[v.isna()].mean().__round__(2),'odd',v[od(x)].mean().__round__(2),'even',v[~od(x)].mean().__round__(2))
F=pd.read_pickle('fl.pkl').set_index('n'); J=J.join(F)
print('=== filler with the trend')
for b in ['t28_fill','t28_core_fill','t28_d46_fill','random_entry','ALL distinct fillers']:
  for p in 'TE':
    x=J[(J.per==p)&((J.book==b) if b[0]!='A' else (J.kind=='fill'))]; x=x[x.kind=='fill'] if b!='random_entry' else x
    if b[0]=='A': x=x.drop_duplicates(['day','rr','strike','t_in'])
    for lab,k in (('45m',x.m45>0),('day',x.mday>0),('both',(x.m45>0)&(x.mday>0))):
        y=x.cost; o=od(x); print(b,p,lab,'with',k.sum(),y[k].mean().__round__(2),'against',(~k).sum(),y[~k].mean().__round__(2),'| odd',round(y[k&o].mean()-y[~k&o].mean(),2),'even',round(y[k&~o].mean()-y[~k&~o].mean(),2))
print('=== t28_fwd vs index give-back'); x=J[(J.book=='t28_fwd')&(J.kind=='pb')]; x['z']=pd.cut(x.gb,[-1,.3,.45,.5,.6,.78,2]); print(x.groupby(['per','z']).cost.agg(['size','mean']).round(2).to_string()); print('same direction as index impulse',x.groupby(['per','same']).cost.agg(['size','mean']).round(2).to_string()); y=J[(J.book=='t28_gap')&(J.kind=='pb')]; print('gap gb',y.gb.describe().round(2).to_dict())
print('=== reversal'); V=pd.read_pickle('rv.pkl').merge(T,on='n'); 
for b in V.book.unique():
    for p in 'TE':
        for lab,q in (('any',V.orig|~V.orig),('origin',V.orig)):
            v=V[(V.book==b)&(V.per==p)&q&V.rev.notna()]; print(b,p,lab,len(v),v.day.nunique(),'rev',v.rev.mean().__round__(2),'odd',v.rev[od(v)].mean().__round__(2),'even',v.rev[~od(v)].mean().__round__(2),'random',v.ctl.mean().__round__(2),'won',(v.rev>0).sum())
J.to_pickle('J.pkl')
