from lib import *; import lib,json,glob
A=pd.concat([pd.read_pickle('own30.pkl'),pd.read_pickle('ownE.pkl')]); A=A[A.book=='straddle_spike'].copy(); L=set(Q.L30)
# 1a filter on the recorded trades: the spike's own record
S={}
for d in B.days():
    p=f'D:/ApexOptions/data/paper/straddle_{d}.jsonl'
    if os.path.exists(p): S[d]=[json.loads(l) for l in open(p)]
sec=lambda s:int(s[:2])*3600+int(s[3:5])*60+int(s[6:8])
def ok(r):
    if r.dte>0: return True
    t=(r.t_in+19800)%86400; m=[x for x in S.get(r.day,[]) if x['leg']==r.rr and -3<=t-sec(x['t0'])<=160]
    return None if not m else m[-1]['excess0_0dte']>=m[-1]['thr']
A['ok']=[ok(r) for r in A.itertuples()]; print('expiry trades',(A.dte==0).sum(),'unmatched',A.ok.isna().sum()); 
for n,f in(('30',A.day.isin(L)),('early',~A.day.isin(L))):
    x=A[f&(A.dte==0)]; print(n,{str(k):(len(g),round(g.cost.mean(),2),round((g.cost+.3).mean(),2),int((g.cost<=0).sum()),g.day.nunique()) for k,g in x.groupby(x.ok.astype(str))})
    o=A[f]; m=o[o.ok!=False]; print('1a filter',n,J(o,m),'| winners lost',int((o[o.ok==False].cost>0).sum()),'losers dropped',int((o[o.ok==False].cost<=0).sum()))
    r=np.random.default_rng(2); ds=sorted(o.day.unique()); a=Q.daily(o); z=[]
    for _ in range(300): s=o.sample(len(m),random_state=int(r.integers(1e9))); z.append((Q.daily(s).reindex(ds).fillna(0)-a).mean())
    print('   random drop of the same number',np.percentile(z,[5,50,95]).round(2))
log('1 spike clock','filter','straddle_spike',A,A[A.ok!=False])
W={c:pd.read_pickle(f'spike_{c}.pkl') for c in('wrong','right')}; norm=A[A.dte>0][['day','t_in','cost','peak_bid']]
def tab(c,ex,seq=True):
    x=W[c]; x=x[x.miss==0].copy(); keep=[]
    for d,g in x.sort_values('i').groupby('day'):
        fr=-1
        for r in g.itertuples():
            if r.i>=fr: keep.append(r.Index); fr=getattr(r,'j_'+ex)+60
    x=x.loc[keep]; x['cost']=x[ex]; return x
base=tab('wrong','d12')
for c,ex,idea,st in(('right','d12','1 spike clock','rebuild'),('wrong','d20','2 spike room','20 pts, old clock'),('wrong','d30','2 spike room','30 pts, old clock'),('right','d20','2 spike room','20 pts, right clock'),('right','d30','2 spike room','30 pts, right clock')):
    n=tab(c,ex); log(idea,st,'straddle_spike',base,n)
    for nm,f in(('30',True),('early',False)): print(idea,st,nm,J(base[base.day.isin(L)==f],n[n.day.isin(L)==f]))
for c in W:
    x=tab(c,'d12'); print(c,x.groupby('day').cost.agg(['size','sum']).round(1).T.to_string())
Y=pd.read_pickle('yard.pkl'); T=pd.read_csv('random_exit_table.csv'); T=T[T.day.isin(Y.day.unique())]; Y['e']=T.expiry_day.values
for nm,f in(('30',Y.day.isin(L)),('early',~Y.day.isin(L))): print('random on expiry days',nm,Y[f&Y.e][['b12','w24','w36','tr12','tr20','tr30']].mean().round(2).to_dict(),(f&Y.e).sum())
flush('rules_spike.csv')
