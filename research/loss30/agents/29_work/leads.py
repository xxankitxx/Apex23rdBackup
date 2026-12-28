from lib29 import *
import tools as L,json
F=L.facts(); days=list(L.L30); E16=list(L.E16); rng=np.random.default_rng(7)
def pv(x):   # one-sided chance of an average this good, day resampling and sign flips, the worse
    x=np.asarray(x,float); n=len(x); W=rng.multinomial(n,[1/n]*n,20000)/n; a=((W@(x-x.mean()))>=x.mean()).mean(); b=((rng.choice([-1,1],(20000,n))@x/n)>=x.mean()-1e-9).mean(); return max(a,b,1/20001),x.mean()/(x.std(ddof=1)/n**.5)
def blind(T,m,ds,el=None):
    """T: day,cost ; m refused. day result with rule less day result when the same share of the eligible trades is dropped blindly"""
    el=np.ones(len(T),bool) if el is None else np.asarray(el); p=m.sum()/el.sum(); i=pd.Index(ds).get_indexer(T.day); x=T.cost.values/100; f=lambda w:np.expm1(np.bincount(i,np.log1p(w*x),len(ds)))*100
    return f((~m).astype(float))-f(np.where(el,1-p,1.)),f((~m).astype(float))-f(np.ones(len(T)))
def rep(n,T,m,ds,el=None):
    T=T.reset_index(drop=True); m=np.asarray(m); z,g=blind(T,m,ds,el); p,s=pv(z); a,b=T.cost[m],T.cost[~m]; el=np.ones(len(T),bool) if el is None else np.asarray(el); pos=np.flatnonzero(el); i=pd.Index(ds).get_indexer(T.day); lx=np.log1p(T.cost.values/100); base=np.bincount(i,lx,len(ds)); tgt=np.expm1(np.bincount(i[~m],lx[~m],len(ds))).mean(); c=0
    for _ in range(2000): q=rng.choice(pos,m.sum(),replace=False); c+=np.expm1(base-np.bincount(i[q],lx[q],len(ds))).mean()>=tgt-1e-12
    # kept book makes money?
    k=np.expm1(np.bincount(i[~m],lx[~m],len(ds)))*100; 
    print(f"{n:44} refused {m.sum()} ({(a<=0).sum()} lost) {a.mean():+.2f} kept {b.mean():+.2f} | day gain {g.mean():+.2f}, against a blind drop {z.mean():+.2f} score {s:.2f} chance {p:.4f}; random refusals as good {c/2000:.4f} | kept day {k.mean():+.2f} chance {pv(k)[0]:.3f}"); return p,c/2000,z
from scipy.stats import norm
def comb(ps): z=[norm.isf(min(.9999,max(p,1e-6))) for p in ps]; return norm.sf(sum(z)/len(z)**.5)
fam=lambda p,n:1-(1-p)**n
JH=[json.loads(l) for l in open(H+'../01_work/out_hist.jsonl')]; JR=[json.loads(l) for l in open(H+'../01_work/out_rec.jsonl')]
H2=pd.DataFrame([dict(day=j['day'],cost=t['net'],i=t['i'],dl=t.get('dear_lvl',np.nan),ex=j['exp']) for j in JH if 'old' in j for t in j['old'].get('apex_edge',[])]); d2=sorted({j['day'] for j in JH if 'old' in j}); print('two years: trades',len(H2),'days',len(d2),'avg',H2.cost.mean().round(2))
# B on recorded days: day series from the files (01 and 28)
M,Z=load(); Me,Ze=load('e16'); 
def ser(M,Z,a,i,s,b): k=np.flatnonzero((M.ag==a)&(M.idea==i)&(M.setting==s)&(M.book==b)); return (Z['z'][k[0]],Z['o'][k[0]],Z['n'][k[0]],Z['c'][k[0]]) if len(k) else None
A=F[F.book=='apex_edge'].sort_values('t_in')
def fromfile(n,M,Z,ds,a,i,s,b='apex_edge'):
    r=ser(M,Z,a,i,s,b)
    if r is None: print(n,'not in the file'); return None
    z,o,nw,c=r; T=A[A.day.isin(ds)]; x=[T[T.day==d].cost.values/100 for d in ds]; N=len(T); p=c.sum()/N; e=np.array([(np.prod(1+(1-p)*v)-1)*100 if len(v) else 0 for v in x]); w=nw-e; q,s_=pv(w); print(f"{n:44} refused {c.sum():.0f} of {N} | day gain {z.mean():+.2f} against blind {w.mean():+.2f} score {s_:.2f} chance {q:.4f}"); return q
print('\nB dearer than at the last crossing'); b30=fromfile('30 sessions',M,Z,days,'28','B','dearer>0'); b16=fromfile('early 16',Me,Ze,E16,'28','B','dearer>0'); fromfile('30 sessions (01)',M,Z,days,'01','A','dearer than 0%')
el=~H2.ex.values; m=(H2.dl>0).values&el; b2=rep('two years',H2,m,d2,el)
for nm,q in(('odd',np.arange(len(d2))%2==0),('even',np.arange(len(d2))%2==1)): ds=[d for d,k in zip(d2,q) if k]; g=H2.day.isin(ds).values; rep('  two years '+nm,H2[g],m[g],ds,el[g])
print('\nA falling knife'); a30=fromfile('30 sessions',M,Z,days,'28','A','z<-1.5'); a16=fromfile('early 16',Me,Ze,E16,'28','A','z<-1.5')
K2=pd.read_pickle(H+'../14_work/two2.pkl'); K2=K2[K2.book=='apex_edge'].sort_values(['day','i']); dk=sorted(set(K2.day)|set(d2)); a2=rep('two years',K2,(K2.z0<-1.5).values,dk); a2b=rep('two years, push read 1 s earlier',K2,(K2.z1<-1.5).values,dk)
print('days up to 26 Nov made the rule; after it:'); r=pd.concat([pd.read_pickle(H+f'raw{i}.pkl') for i in range(3)]); A2=A.assign(k=A.t_in.round(2)).merge(r[r.book=='apex_edge'].drop(columns='book'),on=['day','k'],how='left'); zz=pd.to_numeric(A2.zt,errors='coerce').fillna(pd.to_numeric(A2.zf,errors='coerce')); 
ds=[d for d in days if d>='2026-11-27']; g=(A2.day>='2026-11-27').values; rep('27 Nov on',A2[g],(zz<-1.5).values[g],ds)
print('\nAFTER ALLOWING FOR THE TRIES (n = separate tries)')
for nm,p30,p16,p2 in(('B',b30,b16,b2[0]),('A',a30,a16,a2[0])):
    c=comb([p30,p16,p2]); c2=comb([p30,p2]); print(nm,'30 days',round(p30,4),'early',round(p16,4),'two years',round(p2,4),'| 30 days as best of 150:',round(fam(p30,150),3),'| two years as best of 24 / 150 / 300:',[round(fam(p2,n),2) for n in(24,150,300)],'| all three together',round(c,4),'-> best of 24/150/300',[round(fam(c,n),2) for n in(24,150,300)])
print('\nFILL RULE'); q=M[M.idea.str.startswith('11 ')&(M.ag=='18')]; 
for k in q.index:
    z=Z['z'][k][Z['p'][k]]; p,s=pv(z); print(f"{q.idea[k][:78]:78} {q.setting[k]:14} {q.book[k][:18]:18} days {len(z)} old {Z['o'][k][Z['p'][k]].mean():+.2f} gain {z.mean():+.3f} score {s:.2f} days better {(z>0).sum()} worse {(z<0).sum()} chance {p:.5f} best of 300 {fam(p,300):.3f}")
