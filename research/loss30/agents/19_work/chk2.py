import glob,pickle; from c import *; from f import SET
O=[x for f in glob.glob(W+'f[0-3].pkl') for x in pickle.load(open(f,'rb'))]; di={d:i for i,d in enumerate(L.ALL)}; rng=np.random.default_rng(4); R=[x for x in O if x['src']=='real']; C=[x for x in O if x['src']!='real']
at=lambda x,j: float(x['nx'][min((j+1)//2,len(x['nx'])-1)])
print('fair control: same waits, but any 5 %-up trade still open at that wait (not only the ones that fired)')
n=np.array([x['n'] for x in R]); order=np.argsort(n); sn=n[order]
for k in SET:
    F=[x for x in R if x['fire'][k]>=0]; g=np.array([at(x,x['fire'][k])-x['cost'] for x in F]); w=np.array([x['fire'][k] for x in F]); S=[]
    for _ in range(40):
        lo=np.searchsorted(sn,w,side='right'); ok=lo<len(sn); pick=order[(lo[ok]+rng.random(ok.sum())*(len(sn)-lo[ok])).astype(int)]; S.append(np.mean([at(R[p],j)-R[p]['cost'] for p,j in zip(pick,w[ok])]))
    print(k,len(F),'rule %+.2f'%g.mean(),'any open trade %+.2f'%np.mean(S),'better by %+.2f'%(g.mean()-np.mean(S)),'rule beats %d %% of draws'%(100*np.mean(g.mean()>np.array(S))), 'expiry %+.2f (%d) other %+.2f (%d)'%(g[[x['dte0'] for x in F]].mean(),sum(x['dte0'] for x in F),g[[not x['dte0'] for x in F]].mean(),sum(not x['dte0'] for x in F)))
F=[x for x in R if x['fire'][(2,2)]>=0]; T=pd.DataFrame([dict(g=at(x,x['fire'][(2,2)])-x['cost'],day=x['day'],b=x['books'],cost=x['cost']) for x in F]); print('other side 2 %, by day'); print(T.groupby('day').g.agg(['size','sum']).round(0).T.to_string())
B=T.assign(b=T.b.str.split('|')).explode('b').groupby('b').g.agg(['size','mean']); print(B[B['size']>=30].sort_values('mean').round(2).T.to_string())
E_=[dict(book=b,rest=x['cost']-x['v0'],l=x['cost']<=0,per='early' if di[x['day']]<16 else '30') for x in R for b in x['books'].split('|')]; E_=pd.DataFrame(E_); q=['spot_pb45','c20_9e','s01_ctl_sfut','m2.0_s0.4','m1.5_s0.4','t28_fwd','spot_dc12_t12_first','n01_ctl_price','spot_dual','futures_only','apex_edge','rev_fbreak','thr_hw','s03_recruit','edge_gate_only','t28_gap']
print(E_[E_.book.isin(q)].groupby(['book','per']).agg(n=('l','size'),lost=('l','mean'),rest=('rest','mean')).round(2).unstack().to_string())
# losers after +5: how lost
l=[x for x in R if x['cost']<=0]; print('all up5 losers',len(l),'never +10',np.mean([x['peak']<10 for x in l]).round(2),'touched within 2 min',np.mean([x['touch']<120 for x in l]).round(2))
