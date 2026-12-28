from lib17 import *
import json
W='D:/ApexOptions/research/shadow30/agents/01_work/'; rng=np.random.default_rng(2)
R=[json.loads(l) for l in open(W+'rec.jsonl')]; H=[json.loads(l) for l in open(W+'hist.jsonl')]
print('rec days',len(R),'skipped',[(r['day'],r['skip']) for r in R if 'skip' in r],'hist',len(H),'skip',sum('skip' in r for r in H))
S=pd.DataFrame([(r['day'],*t[:6]) for r in R if 'c' in r for t in r['c']['apex_edge']],columns='day i o rr K cost why'.split())
T=pd.concat([Q.t30().assign(p='30'),Q.early().assign(p='16')]); T=T[T.book=='apex_edge'].copy(); T['i']=[(r.t_in+19800)%86400-33300 for r in T.itertuples()]
used=set(); m=[]
for r in T.itertuples():
    z=S[(S.day==r.day)&(S.rr==r.rr)&((S.i+1-r.i).abs()<120)&~S.index.isin(used)]
    if len(z): j=(z.i+1-r.i).abs().idxmin(); used.add(j); m.append((True,z.loc[j].K==r.strike,z.loc[j].cost,z.loc[j].i+1-r.i))
    else: m.append((False,None,np.nan,np.nan))
T[['m','same','sim','dt']]=m; T['m']=T.m.astype(bool); S['m']=S.index.isin(used); S['p']=np.where(S.day.isin(Q.L30),'30','16')
for p in('30','16'):
    a=T[T.p==p]; s=S[S.p==p]; k=a[a.m]
    print(p,'real',len(a),'avg',a.cost.mean().round(2),'lost',(a.cost<=0).sum(),'| matched',len(k),'real',k.cost.mean().round(2),'sim',k.sim.mean().round(2),'| missed',len(a)-len(k),'avg',a[~a.m].cost.mean().round(2),'lost',(a[~a.m].cost<=0).sum(),'| sim all',len(s),'avg',s.cost.mean().round(2),'lost',(s.cost<=0).sum(),'| sim extra',(~s.m).sum(),'avg',s[~s.m].cost.mean().round(2),'lost',(s[~s.m].cost<=0).sum())
print(T[~T.m][['day','time_in' if 'time_in' in T else 'rr','rr','cost','reason']].assign(t=[hms(int(x+900)) for x in T[~T.m].i]).to_string())
k=T[T.m]; print('real-sim diff abs>3:',((k.cost-k.sim).abs()>3).sum(),'of',len(k),'sum',(k.cost-k.sim).sum())
h=pd.DataFrame([(r['day'],*t[:6]) for r in H if 'c' in r for t in r['c']['apex_edge']],columns='day i o rr K cost why'.split()); D=sorted(r['day'] for r in H if 'c' in r)
s=h.groupby('day').cost.sum().reindex(D).fillna(0).values; n=h.groupby('day').size().reindex(D).fillna(0).values
b=np.array([(lambda j:s[j].sum()/n[j].sum())(rng.integers(0,len(s),len(s))) for _ in range(5000)])
print('two years',len(h),'lost',(h.cost<=0).sum(),'avg',h.cost.mean().round(2),'90%',np.percentile(b,[5,95]).round(2),'days',len(D),'trades/day',len(h)/len(D),'losing days',(h.groupby('day').cost.sum()<=0).sum())
sd=S[S.p=='30']
for nm,L in(('real 3.41',3.41),('sim same tool',sd.cost.mean())):
    for add in (0,.94,1.38,2.21):
        q=np.array([(lambda j:s[j].sum()/n[j].sum()+add)(rng.choice(len(s),30,replace=False)) for _ in range(20000)])
        w=np.array([s[j:j+30].sum()/n[j:j+30].sum()+add for j in range(len(s)-29)]); nb=[s[j:j+30].sum()/n[j:j+30].sum()+add for j in range(0,len(s)-29,30)]
        print(nm,'shift',add,'overlap',(w>=L).sum(),'of',len(w),'separate stretches',sum(x>=L for x in nb),'of',len(nb),'best',max(w).round(2),'| random 30 days reach it %.2f %%'%((q>=L).mean()*100),'z',(L-q.mean())/q.std())
r=T[T.p=='30']; g=r.groupby('day').cost.agg(['sum','size']).values; b=np.array([(lambda j:g[j,0].sum()/g[j,1].sum())(rng.integers(0,len(g),len(g))) for _ in range(5000)]); print('live avg 90%',np.percentile(b,[5,95]),'share<=0',(b<=0).mean())
all_=T.groupby('day').cost.agg(['sum','size']).values; b=np.array([(lambda j:all_[j,0].sum()/all_[j,1].sum())(rng.integers(0,len(all_),len(all_))) for _ in range(5000)]);print('all46',T.cost.mean(),np.percentile(b,[5,95]))
print('--- same yardstick on two years: apex minus random purchases with its exits')
rb=pd.DataFrame([(r['day'],t[2],t[4]) for r in H if 'c' in r for t in r['c'].get('R|bracket',[])],columns='day rr cost'.split()); print('random',len(rb),rb.cost.mean().round(2),'by side',rb.groupby('rr').cost.mean().round(2).to_dict())
rn=rb.groupby('day').cost.agg(['sum','size']).reindex(D).fillna(0).values
def gap(j): return s[j].sum()/n[j].sum()-rn[j,0].sum()/rn[j,1].sum()
b=[gap(rng.integers(0,len(s),len(s))) for _ in range(4000)]; print('gap',round(gap(np.arange(len(s))),2),np.percentile(b,[5,95]).round(2))
q=np.array([gap(rng.choice(len(s),30,replace=False)) for _ in range(10000)]); print('random 30 days with gap>=3.99: %.2f %%, spread of a 30-day gap %.2f'%((q>=3.99).mean()*100,q.std()))
A=pd.concat([Q.t30()]); z=A.groupby('book').cost.agg(['size','mean']); z=z[z['size']>=30].sort_values('mean',ascending=False); print(len(z),'books 30+ trades; best',z.head(6).round(2).to_dict('index'))
