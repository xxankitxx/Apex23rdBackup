from g import *
# hindsight best, with luck check (books made edge-free), and shuffled-day check
M,T,bk,ac=pickle.load(open(H+'M.pkl','rb')); U=json.load(open(H+'U.json'))['U']; rng=np.random.default_rng(8); P1=ser(['apex_edge','orb_right'])
X=M.loc[L30,U].values; Tr=T.loc[L30,U].values
def sc(X,G): g=np.stack([X[:,G[:,j]] for j in range(G.shape[1])]).mean(0); return np.log(np.maximum(1+g/100,.02)).mean(0),g.mean(0)/(g.std(0)+1e-9),g
X0=X-X.mean(0)+np.median(X.mean(0))*Tr.mean(0)*0      # every book: zero average day
for k in (2,3,4):
    G=np.array(list(itertools.combinations(range(len(U)),k))); mo,st,g=sc(X,G); tr=np.stack([Tr[:,G[:,j]] for j in range(k)]).any(0); lose=((g<=0)&tr).sum(0)
    print(f'--- hindsight, groups of {k}: {len(G)}')
    S=lambda i:[M.loc[L30,[U[j] for j in G[i]]],T.loc[L30,[U[j] for j in G[i]]],'|'.join(U[j] for j in G[i])]
    pick=dict(money=np.argsort(-mo)[:3],losing=np.lexsort((-mo,lose))[:3],steady=np.argsort(-st)[:2]); Rr=[]
    for h,ii in pick.items():
        for i in ii: r=rep(*S(i)); r['what']=h+': '+r['what']; r['early_day']=round(M.loc[E16,[U[j] for j in G[i]]].mean(axis=1).mean(),1); r['early_lost']=int((M.loc[E16,[U[j] for j in G[i]]].mean(axis=1)[T.loc[E16,[U[j] for j in G[i]]].any(axis=1)]<=0).sum()); Rr.append(r)
    pd.set_option('display.max_colwidth',90); tab(Rr)
    n=dict(m=[],s=[]); 
    for q in range(200 if k<4 else 60):
        a,b,_=sc(X0[rng.integers(0,30,30)],G); n['m'].append(a.max()); n['s'].append(b.max())
    print('luck: books with no edge at all give a best group this good or better: money %.0f %%, steadiness %.0f %%'%(100*np.mean(np.array(n['m'])>=mo.max()),100*np.mean(np.array(n['s'])>=st.max())))
# do they help each other, or only average?
print('--- shuffled days: losing days / worst / shared growth, real against 4000 shuffles of each member')
Mx=M.assign(pair=P1); 
for p in (['apex_edge','orb_right'],['pair','c20_9y'],['apex_edge','orb_right','c20_9y'],['apex_edge','spot_dc12_t12'],['apex_edge','sq_expand'],['c20_9y','spot_dc12_t12'],['pair','c20_9y','spot_dc12_t12'],['pair','sq_expand'],['pair','rev_fbreak'],['pair','orbfade'],['pair','m1.5_s0.4'],['pair','ch_break']):
    a=Mx.loc[L30,p].values; g=a.mean(1); f=lambda g:((g<=0).sum(),np.quantile(g,.1),np.prod(1+g/100)); z=np.array([f(np.stack([rng.permutation(a[:,j]) for j in range(a.shape[1])],1).mean(1)) for _ in range(4000)]); r=f(g)
    print('%-32s losing-or-flat %d (chance %.1f, as few %.0f %%) | bad day (1 in 10) %.1f (%.1f) | grow x%.2f (%.2f)'%('|'.join(p),r[0],z[:,0].mean(),100*np.mean(z[:,0]<=r[0]),r[1],z[:,1].mean(),r[2],np.median(z[:,2])))
