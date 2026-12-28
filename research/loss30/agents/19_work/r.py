import glob,pickle; from c import *; from f import SET,FN
from sklearn.ensemble import HistGradientBoostingRegressor as HG
from sklearn.linear_model import Ridge
NM={1:'fear',2:'other side',3:'big stocks',4:'banks',5:'climax',6:'neighbours',7:'learned'}
O=[x for f in glob.glob(W+'f[0-3].pkl') for x in pickle.load(open(f,'rb'))]; di={d:i for i,d in enumerate(L.ALL)}; rng=np.random.default_rng(4)
for x in O: x['di']=di[x['day']]
R=[x for x in O if x['src']=='real']; C=[x for x in O if x['src']!='real']; print(len(R),len(C))
def at(x,j): return float(x['nx'][min((j+1)//2,len(x['nx'])-1)])
# learned seller
def xy(S): 
    r=[(x['di'],s[2],np.clip(x['cost']-s[1],-15,15),n) for n,x in enumerate(S) for s in x['snap']]; return np.array([a[0] for a in r]),np.array([a[1] for a in r],float),np.array([a[2] for a in r]),np.array([a[3] for a in r])
d,X,y,n=xy(R); X[~np.isfinite(X)]=np.nan; dc,Xc,yc,nc=xy(C); Xc[~np.isfinite(Xc)]=np.nan; med=np.nanmedian(X,0); sd=np.nanstd(X,0)+1e-9; z=lambda A:np.clip(np.nan_to_num((np.where(np.isnan(A),med,A)-med)/sd),-4,4)
pg,pl,pc=np.full(len(y),np.nan),np.full(len(y),np.nan),np.full(len(yc),np.nan)
for h in(0,1):
    tr,te=d%2==h,d%2!=h; m=HG(max_depth=3,learning_rate=.04,max_iter=150,min_samples_leaf=150,l2_regularization=10,random_state=0).fit(X[tr],y[tr]); pg[te]=m.predict(X[te]); pc[dc%2!=h]=m.predict(Xc[dc%2!=h]); pl[te]=Ridge(300).fit(z(X[tr]),y[tr]).predict(z(X[te]))
    for nm,p in(('trees',pg),('linear',pl)): print('trained on half',h,nm,'unseen half: agreement %.3f'%np.corrcoef(p[te],y[te])[0,1],'worst fifth rest %+.2f best fifth %+.2f all %+.2f'%(y[te][p[te]<=np.quantile(p[te],.2)].mean(),y[te][p[te]>=np.quantile(p[te],.8)].mean(),y[te].mean()))
print('random purchases: agreement %.3f'%np.corrcoef(pc,yc)[0,1])
for S,p,nn in((R,pg,n),(C,pc,nc)):
    ws=[s[0] for x in S for s in x['snap']]
    for x in S:
        for c in(0,.5,1): x['fire'][(7,c)]=-1
    for i in range(len(p)):
        for c in(0,.5,1):
            if p[i]<-c and S[nn[i]]['fire'][(7,c)]<0: S[nn[i]]['fire'][(7,c)]=ws[i]
print('single readings at the first +5: agreement with the rest, odd / even days / random purchases'); s0=np.array([s[0]==0 for x in R for s in x['snap']]); c0=np.array([s[0]==0 for x in C for s in x['snap']])
def rk(a,b): 
    o=np.isfinite(a)&np.isfinite(b); return pd.Series(a[o]).rank().corr(pd.Series(b[o]).rank())
for i,k in enumerate(FN): print(f"{k:8s} {rk(X[s0&(d%2==1),i],y[s0&(d%2==1)]):+.3f} {rk(X[s0&(d%2==0),i],y[s0&(d%2==0)]):+.3f} {rk(Xc[c0,i],yc[c0]):+.3f}")
out=[]; allset=SET+[(7,0),(7,.5),(7,1)]; L30=set(L.L30)
for k in allset:
    F=[x for x in R if x['fire'][k]>=0]; w=np.array([x['fire'][k] for x in F]); old=np.array([x['cost'] for x in F]); new=np.array([at(x,j) for x,j in zip(F,w)]); g=new-old; dd=np.array([x['di'] for x in F]); ds=np.unique(dd); m=lambda q:g[q].mean() if q.sum() else np.nan
    e=dd<16; sh=[]
    for _ in range(100): p=rng.permutation(w); sh.append(np.mean([at(x,min(j,x['n']-1)) for x,j in zip(F,p)]-old))
    v0=np.array([x['v0'] for x in F]); dg=pd.Series(g).groupby(dd).agg(['sum','size']); b=dg['sum'].idxmax(); i=rng.integers(0,len(dg),(2000,len(dg))); q=dg.values[i].sum(1); q=q[:,0]/q[:,1]; G=[at(x,x['fire'][k])-x['cost'] for x in C if x['fire'][k]>=0]
    fam=lambda s:np.array([any(t in x['books'].split('|') for t in s) for x in F]); pr=fam(['apex_edge','spot_orb45']); ld=fam(['c20_9y'])
    out.append(dict(idea=NM[k[0]],set=k[1],fired=len(F),days=len(ds),saved=int(((old<=0)&(new>0)).sum()),lost_w=int(((old>0)&(new<=0)).sum()),cut_w=int(((old>0)&(g<0)).sum()),gain=g.mean(),lo=np.percentile(q,5),hi=np.percentile(q,95),odd=m((dd%2==1)&~e),even=m((dd%2==0)&~e),early=m(e),nobest=g[dd!=b].mean(),shuf=np.mean(sh),beats=100*np.mean(g.mean()>np.array(sh)),plain5=(v0-old).mean(),rnd=np.mean(G) if G else np.nan,nrnd=len(G),pair_n=int(pr.sum()),pair=m(pr),ldr_n=int(ld.sum()),ldr=m(ld)))
T=pd.DataFrame(out).round(2); T.to_csv(W+'ideas.csv',index=False); pd.set_option('display.width',300,'display.max_columns',50); print(T.to_string(index=False))
# rules.csv
A=rows(); bks=['apex_edge','spot_orb45','edge_bracket_only','c20_9y','t28_gap','spot_ft_prem10','spot_dc12_t12_first','adv_expand']; pos={x['trade']:x for x in R}; o=[]; A=A[A.book.isin(bks)].sort_values('t_in'); day=lambda v:((1+np.array(v)/100).prod()-1)*100
for (b,dy),v in A.groupby(['book','day']):
    old=v.cost.values
    for k in allset:
        nw=[at(pos[t],pos[t]['fire'][k]) if t in pos and pos[t]['fire'][k]>=0 else c for t,c in zip(v.trade,v.cost)]; o.append((NM[k[0]],k[1],b,dy,round(day(old),2),round(day(nw),2),int(sum(abs(a-c)>1e-6 for a,c in zip(nw,old)))))
Q=pd.DataFrame(o,columns='idea setting book day old_day_pct new_day_pct changed_trades'.split()); Q.to_csv(W+'rules.csv',index=False)
Q['g']=Q.new_day_pct-Q.old_day_pct; Q['p']=np.where(Q.day.isin(L.L30),'g30','g16'); print(Q.pivot_table(index=['idea','setting'],columns=['book','p'],values='g',aggfunc='mean').round(1).to_string())
