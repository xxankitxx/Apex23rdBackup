from core import *
import json,pickle
S30=set(Q.L30); out=[]
def rows():
    E=dist(); keep=[]
    for day,g in E.groupby('day'):
        for b in('lvl_trail','spot_dual_lvl','spot_dual_rg','spot_dual')+tuple(BK):
            x=g[[b in q for q in g.books]]
            if len(x): keep.append(x.assign(src=b)); break
    return pd.concat(keep)
E=rows(); print(E.groupby('src').day.agg(['size','nunique']))
R=Q.B.trades(); R=R[(R.book=='random_entry')&R.t_out.notna()]
def do(day,key,rr,t,entry,pb,lv,why,strike,kind,rec=None):
    D=B.day(day); k=D.ix[key]; i=D.sec(t); d=1 if rr=='CE' else -1; sp=spot(day); px=prem(day,k); ok=key[:-2]+('PE' if rr=='CE' else 'CE'); opp=prem(day,D.ix[ok]) if ok in D.ix else None; zero=key.split('|')[2]==day
    L0=level0(why) if kind=='fam' else (sp[i]-d*2 if zero else None)
    f=facts(sp,px,opp,float(D.ask[k,i]),i,d,zero,pb['ext_px'] if pb else None,900)
    v=variants(sp,px,i,entry,d,pb,lv,zero,L0,f,lambda a,j:net(D,k,a,j)[0],FLAT)
    out.append(dict(kind=kind,day=day,key=key,i=i,d=d,zero=zero,pull=bool(pb),L0=L0,f=f,v=v,rec=rec))
for r in E.itertuples(): do(r.day,r.key,r.rr,r.t_in,r.entry,r.pb,r.lv,r.why,r.strike,'fam')
for r in R.sort_values('t_in').itertuples():
    D=B.day(r.day); k=B.key(r); i=D.sec(r.t_in)
    if k in D.ix and i<FLAT-120 and i>1500: do(r.day,k,r.rr,r.t_in,r.entry,None,None,'',r.strike,'rand')
pickle.dump(out,open('D:/ApexOptions/research/loss30/agents/04_work/tape.pkl','wb'))
x=[o for o in out if o['kind']=='fam']; print(len(x),len(out)); F=pd.read_pickle('D:/ApexOptions/research/loss30/agents/04_work/fam.pkl'); F=F[F.book=='lvl_trail']; F['s']=[B.day(a).sec(b) for a,b in zip(F.day,F.t_out)]; F['i']=[B.day(a).sec(b) for a,b in zip(F.day,F.t_in)]
m={(a,b):(c,s) for a,b,c,s in zip(F.day,F.i,F.cost,F.s)}; z=[(o['v']['LT:base'],m[o['day'],o['i']]) for o in x if (o['day'],o['i']) in m]; print('match within 5 s',np.mean([abs(a[2]-b[1])<=5 for a,b in z]),'sim avg',np.mean([a[0] for a,b in z]),'real',np.mean([b[0] for a,b in z]))
print(pd.DataFrame([o['f'] for o in x]).describe().round(2))
