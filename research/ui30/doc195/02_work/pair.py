import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import sys,math,time,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
W='research/ui30/doc195/02_work/'; sys.path.insert(0,W); import points as P; H=10; t0=time.time()
L=pd.read_pickle(W+'all.pkl.gz'); wi=np.load(W+'windows.npz')['win_in']; last=np.round(wi[:,:,0].astype(float),2); e=L.entry.values.astype(float)
L['near_rep']=np.where(np.abs(last[:,H-1]/e-1)<np.abs(last[:,H]/e-1),100*(last[:,H-1]/e-1),100*(last[:,H]/e-1)); L['l_m1']=100*(last[:,H-1]/e-1)
B=sys.argv[1:] or ['apex_edge','spot_orb45']; S=L[L.book.isin(B)].copy(); S['tf']=S.true_fill.astype(str)=='True'; S['to']=S.t_out.fillna(S.t_in+S.hold_s)
buf=[];off=[0];meta=[]
for day,g in S.groupby('day'):
    z=np.load(f'research/books25dec/px/{day}.npz',allow_pickle=False); ix={str(k):i for i,k in enumerate(z['keys'])}; A=z['a']; age=z['age']; base=int(z['base'])
    for r in g.itertuples():
        i=math.floor(r.t_in)-base; j=math.floor(r.to)-base; k=ix[r.key]; a,b=max(0,i-10),min(A.shape[1],j+11)
        buf.append(np.column_stack([A[k,a:b],age[k,a:b]]).astype(np.float32)); off.append(off[-1]+b-a); meta.append((r.Index,i,j,a,base))
P.X=np.concatenate(buf); P.off=np.array(off); P.meta=np.array(meta); P.at={int(m[0]):n for n,m in enumerate(meta)}; P.S=S
S['gapb']=S.gap.astype(str)=='True'; S['f_price']=~(S.near.abs()<=1); oth=S.gapb|~(S.share>=.8)|~(S.gap_long<=10)|~(S.first_s<=5); S['f_share']=~(S.share>=.8); S['f_gap']=~(S.gap_long<=10); S['f_late']=~(S.first_s<=5)
S['bad']=S.f_price|oth; S['bad2']=~(S.near_rep.abs()<=1)|oth
R=pd.DataFrame([P.one(r,0) for r in S.itertuples()],index=S.index); R['day']=S.day; R['t_in']=S.t_in; R['bad']=S.bad; R['bad2']=S.bad2; R['book']=S.book
pd.set_option('display.width',250)
for b in B:
    Q=R[R.book==b]; q=S[S.book==b]; print(f'\n== {b}: rows {len(Q)}; price flags {int(q.f_price.sum())}, of these exact on the second before {int((q.f_price&(q.l_m1.abs()<.005)).sum())}; other flags {int((q.bad&~q.f_price).sum())}; part of the second at which it buys, median {(q.t_in%1).median():.3f}')
    print(pd.concat([P.five(Q,'all'),P.five(Q[~Q.bad],'document screen'),P.five(Q[~Q.bad2],'repaired screen'),P.five(Q[Q.bad],'removed by document')],axis=1).iloc[:-3].to_string())
    m0=Q.mark0; print('  red at the purchase itself: winners',int((m0[Q.out>0]<0).sum()),'/',int((Q.out>0).sum()),' losers',int((m0[Q.out<0]<0).sum()),'/',int((Q.out<0).sum()))
print(round(time.time()-t0,1),'s')
R.to_pickle(W+'R_'+'_'.join(B)+'.pkl')
rng=np.random.default_rng(195); Q=R[R.s60.notna()]; g=[v for _,v in Q.groupby('day')]
def f(q): a=q[q.s60<0]; b=q[q.s60>=0]; return 100*(a.out<0).mean()-100*(b.out<0).mean(), (a.out-a.s60).sum()
T=[(np.array([(v.s60<0).sum(),((v.s60<0)&(v.out<0)).sum(),(v.s60>=0).sum(),((v.s60>=0)&(v.out<0)).sum(),(v.out-v.s60)[v.s60<0].sum()])) for v in g]; T=np.array(T); s=T.sum(0); o=[]
for _ in range(5000):
    t=T[rng.integers(0,len(T),len(T))].sum(0); o.append((100*t[1]/max(t[0],1)-100*t[3]/max(t[2],1),t[4]))
o=np.array(o); print('\nALL THESE BOOKS: red at 60 s on full size',int(s[0]),'lost',int(s[1]),f'= {100*s[1]/s[0]:.0f} %; not red',int(s[2]),'lost',int(s[3]),f'= {100*s[3]/s[2]:.0f} %; difference 95 % by days',np.round(np.quantile(o[:,0],[.025,.975])),'points; exits minus marks Rs',round(s[4]),'95 %',np.round(np.quantile(o[:,1],[.025,.975])))
