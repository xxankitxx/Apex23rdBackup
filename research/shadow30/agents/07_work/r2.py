from lib import *
import pickle
P=pickle.load(open('r1.pkl','rb')); C='day t_in cost tag'.split(); R=pd.DataFrame(P['R'],columns=['idea','setting']+C); Y=pd.DataFrame(P['Y'],columns=C); K=pd.DataFrame(P['copy'],columns=C)
F=pd.read_pickle('feat.pkl'); rng=np.random.default_rng(3); out=[]
def dd(x,ds): return Q.daily(x.dropna(subset=['cost'])).reindex(ds).fillna(0)
key=lambda x:set(zip(x.day,x.t_in.round(0),x.cost.round(1)))
for (i,s),n in R.groupby(['idea','setting'],sort=False):
    o=K if i in 'CF' else Y; n=n.dropna(subset=['cost']); a=dd(o,Q.L30); b=dd(n,Q.L30); z=(b-a).values; e=(dd(n,Q.E16)-dd(o,Q.E16)); o3=o[o.day.isin(Q.L30)]; n3=n[n.day.isin(Q.L30)]
    ch=key(o3)^key(n3); cd={d:max(len([1 for c in key(o3)-key(n3) if c[0]==d]),len([1 for c in key(n3)-key(o3) if c[0]==d])) for d in Q.L30}
    m=[z[rng.integers(0,30,30)].mean() for _ in range(2000)]; lost=[c for c in key(o3)-key(n3)]
    print(f"{i} {s:28} day {a.mean():+.2f}->{b.mean():+.2f} gain {z.mean():+.2f} ({np.percentile(m,5):+.1f},{np.percentile(m,95):+.1f}) odd {z[::2].mean():+.2f} even {z[1::2].mean():+.2f} w/o best day {(z.sum()-z.max())/29:+.2f} | better {int((z>.01).sum())} worse {int((z<-.01).sum())} | changed {sum(cd.values())} on {sum(v>0 for v in cd.values())} d | trades {len(o3)}->{len(n3)} lost {int((o3.cost<=0).sum())}->{int((n3.cost<=0).sum())} avg {o3.cost.mean():+.2f}->{n3.cost.mean():+.2f} sum {o3.cost.sum():+.0f}->{n3.cost.sum():+.0f} | early gain {e.mean():+.2f} trades {len(o)-len(o3)}->{len(n)-len(n3)} sum {o.cost.sum()-o3.cost.sum():+.0f}->{n.cost.sum()-n3.cost.sum():+.0f}; losing days {int((a<0).sum())}->{int((b<0).sum())}")
    for d in Q.L30: out.append((i,s,'c20_9y',d,round(a[d],3),round(b[d],3),cd[d]))
    if i in 'DG':
        X=float(s.split()[-1]); f=F[F.day.isin(Q.L30)]; dr=f[~((f.dist<=X) if i=='D' else (f.rp>=X))]; r=[f.cost.sample(len(dr),random_state=int(q)).sum() for q in rng.integers(0,1e9,2000)] if len(dr) else [0]
        print(f"     refused {len(dr)}: winners {int((dr.cost>0).sum())} losers {int((dr.cost<=0).sum())} sum {dr.cost.sum():+.0f}; random drop of as many is as good in {100*np.mean(np.array(r)<=dr.cost.sum()):.0f} %")
pd.DataFrame(out,columns='idea setting book day old_day_pct new_day_pct changed_trades'.split()).to_csv('rules.csv',index=False)
print('random-entry control C,F:',{k:(len(v),round(np.nanmean([x[1] for x in v]),2)) for k,v in P['RC'].items()})
k0=pd.DataFrame(P['RC'][(.15,900)]); 
print('B added:',{k//60:(len(v),round(np.nanmean([x[2] for x in v]),2),sum(x[2]<=0 for x in v),len({x[0] for x in v})) for k,v in P['late'].items()},'other side',{k//60:(len(v[0]),round(np.nanmean(v[0]),2)) for k,v in P['Bc'].items()},'random',{k//60:(len(v[1]),round(np.nanmean(v[1]),2)) for k,v in P['Bc'].items()})
for s,g in R[(R.idea=='E')&(R.tag=='added')].groupby('setting'): print('E added',s,len(g),g.day.nunique(),'d, mean %.2f'%g.cost.mean(),'lost',(g.cost<=0).sum(),'30:%.2f early:%.2f'%(g[g.day.isin(Q.L30)].cost.mean(),g[~g.day.isin(Q.L30)].cost.mean()),'other side %.2f random %.2f'%(np.nanmean(P['Ec'][s][0]),np.nanmean(P['Ec'][s][1])))
