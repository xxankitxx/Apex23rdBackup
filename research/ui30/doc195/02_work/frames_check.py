"""Was the price an account booked still on offer? Every order-book-priced purchase and sale of 23 and 24 Dec against the frames on the tape:
the frame it could see, the first frame AFTER the moment, and the first new quote after it. The whole quantity is walked through the five levels."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import glob,pickle,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
W='research/ui30/doc195/02_work/'; L=pd.read_pickle(W+'all.pkl.gz'); L=L[L.true_fill.astype(str)=='True'].copy(); A=pd.read_pickle(W+'acct2.pkl')
Q={};D={}
for f in sorted(glob.glob(W+'frames_2026-12-2*.pkl')):
    day=f[-16:-6] if f.endswith('_a.pkl') or f.endswith('_b.pkl') else ''
    for r in pickle.load(open(f,'rb')): (Q if r[2]=='q' else D).setdefault((day,r[0]),[]).append(r)
for d in (Q,D):
    for k in d: d[k].sort(key=lambda r:r[1])
def walk(lv,q,buy):                       # average price of the whole quantity in the visible levels; None when they do not cover it
    need=q; cost=0
    for b,bq,a,aq in lv:
        p,s=(a,aq) if buy else (b,bq)
        if not (p>0 and s>0): continue
        x=min(need,s); cost+=x*p; need-=x
        if need<=0: return cost/q
    return None
def look(day,key,t,q,buy):
    o={}; qs=Q.get((day,key),[]); ds=D.get((day,key),[]); c=6 if buy else 4
    i=-1
    for n,r in enumerate(qs):
        if r[1]<=t: i=n
        else: break
    if i<0: return o
    j=i
    while j>0 and qs[j][8]==qs[j-1][8] and qs[j][4:8]==qs[j-1][4:8]: j-=1
    o.update(last=qs[i][3],q_px=qs[i][c],q_age=t-qs[j][1])
    m=i+1
    while m<len(qs) and qs[m][8]==qs[i][8] and qs[m][4:8]==qs[i][4:8]: m+=1
    if m<len(qs): o.update(nq_px=qs[m][c],nq_wait=qs[m][1]-t)
    k=-1
    for n,r in enumerate(ds):
        if r[1]<=t: k=n
        else: break
    e=2 if buy else 0
    if k>=0: o.update(d_px=ds[k][4][0][e],d_age=t-ds[k][1],d_walk=walk(ds[k][4],q,buy))
    if k+1<len(ds): o.update(nd_px=ds[k+1][4][0][e],nd_wait=ds[k+1][1]-t,nd_walk=walk(ds[k+1][4],q,buy))
    return o
R=[]
for r in L.itertuples():
    for side,t,px,basis in (('buy',r.t_in,r.fill_entry,r.fill_in),('sell',r.t_out,r.fill_exit,r.fill_out)):
        o=look(r.day,r.key,float(t),int(r.qty),side=='buy'); R.append(dict(day=r.day,book=r.book,row=r.row,key=r.key,side=side,t=float(t),qty=int(r.qty),px=float(px),basis=basis,signal=float(r.trigger_t) if side=='buy' and r.trigger_t==r.trigger_t else np.nan,**o))
R=pd.DataFrame(R); acc=set(zip(A.day,A.book,A.row)); R['acct']=[x in acc for x in zip(R.day,R.book,R.row)]; R.to_pickle(W+'frames_check.pkl')
print('legs',len(R),'with packets round them',int(R.q_px.notna().sum()),'without',int(R.q_px.isna().sum()))
R=R[R.q_px.notna()]
U=R.drop_duplicates(['day','key','side','t','qty','px']); V=R.sort_values('acct',ascending=False).drop_duplicates(['day','key','side','t'])
pd.set_option('display.width',260); cols=['day','key','side','qty','px','basis','last','q_px','q_age','d_px','d_age','d_walk','nq_px','nq_wait','nd_px','nd_wait','nd_walk']
print('\nTHE ACCOUNT, 8 purchases and 8 sales'); print(R[R.acct][cols].round(2).to_string())
def s(Z,nm):
    for side in ('buy','sell'):
        z=Z[Z.side==side]; g=-1 if side=='buy' else 1
        for c,t in (('nq_px','next new quote'),('nd_px','next frame, best price'),('nd_walk','next frame, whole quantity')):
            y=z[z[c].notna()&(z[c]>0)]; e=100*(y.px/y[c]-1)*g*-1 if side=='buy' else 100*(y.px/y[c]-1)
            e=100*(y[c]/y.px-1) if side=='buy' else 100*(y.px/y[c]-1)      # plus = the account was treated too kindly
            print(f'  {nm:26} {side:4} {t:28} n {len(y):3d}  too kind by mean {e.mean():+.3f} %  median {e.median():+.3f} %  share too kind {100*(e>.001).mean():.0f} %, too harsh {100*(e<-.001).mean():.0f} %')
print(); s(R[R.acct],'account (8 trades)'); s(V,'every distinct moment'); 
for b in ('sweep','touch','ltp'): s(V[V.basis==b],'  '+b)
z=V[V.side=='buy']; print('\nframe age at the purchase: median',round(z.d_age.median(),2),'s, 90 % under',round(z.d_age.quantile(.9),2),'s; quote own age median',round(z.q_age.median(),2)); print('frame from before the signal, sweep purchases:',int(((z.basis=='sweep')&(z.t-z.d_age<z.signal)).sum()),'of',int((z.basis=='sweep').sum()),'; touch purchases whose quote is from before the signal:',int(((z.basis=='touch')&(z.t-z.q_age<z.signal)).sum()),'of',int((z.basis=='touch').sum()))
up=z[z['last']>z.q_px+.001]; print('last price above the ask at the purchase:',len(up),'of',len(z),'; there the next new ask was higher by',round((100*(up.nq_px/up.q_px-1)).mean(),2),'%, next frame walk against the booked price',round((100*(up.nd_walk/up.px-1)).mean(),2),'%')
