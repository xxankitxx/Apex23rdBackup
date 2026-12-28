"""Builds every distinct futures-push purchase with what the tape knew at that second. -> ev.pkl (small)"""
import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, numpy as np, pandas as pd, calendar, time
F=L.facts(); R=pd.read_pickle('D:/ApexOptions/research/shadow30/agents/10_work/raw.pkl')
F=F[F.book.isin(R.book.unique())].copy(); F['m']=(F.t_in*1000).round(); R['m']=(R.t_in*1000).round()
c=[x for x in R.columns if x.startswith(('T_','I_','w_')) or x in('dir','trigger_t','episode','fut_in','delta_in')]
F=F.merge(R[['day','book','m']+c].drop_duplicates(['day','book','m']),on=['day','book','m'],how='left')
print(len(F),F.dir.isna().sum()); out=[]
for d,g in F.groupby('day'):
    with np.load(f'D:/ApexOptions/data/research/fastlab/{d}.npz') as z:
        K=[int(k) for k in z['K']]; f=pd.Series(z['fmid']).ffill(limit=10).values; fw=pd.Series(z['fwd']).ffill(limit=10).values; o=z['opt']; t0=int(z['t_open'])
    n=len(f)
    for r in g.itertuples():
        i=int(r.t_in)-t0; tg=int(r.trigger_t)-t0 if pd.notna(r.trigger_t) else i-1; x=dict(ix=r.Index); s=r.dir; q=None
        if int(r.strike) in K and 0<=i<n-1: q=o[:,K.index(int(r.strike)),0 if r.rr=='CE' else 1]
        if q is not None:
            mid=(q[:,0]+q[:,1])/2; dl=abs(r.delta_in) if pd.notna(r.delta_in) else .6; x.update(b0=q[i,0],a0=q[i,1],mid0=mid[i])
            for w in (15,30,60,300):
                if i>=w:
                    ff=(f[i]-f[i-w])*s; ww=(fw[i]-fw[i-w])*s; x[f'f{w}']=ff; x[f'fw{w}']=ww; x[f'o{w}']=mid[i]-mid[i-w]; x[f'over{w}']=(mid[i]-mid[i-w]-dl*ff)/mid[i]*100; x[f'iv{w}']=(mid[i]-mid[i-w]-dl*ww)/mid[i]*100
            x['prem_ov']=mid[i]-mid[max(0,i-60):i+1].min()
            for w in (5,10,20,30,60,120,300):
                j=min(i+w,n-1); x[f'af{w}']=(f[j]-f[i])*s; x[f'ab{w}']=(q[j,0]/q[i,1]-1)*100-.3
            e=min(int(r.t_out)-t0,n-1); xx=(f[i:e+1]-f[i])*s; x['mfe']=np.nanmax(xx); x['mae']=np.nanmin(xx); x['fend']=xx[-1]; x['oend']=mid[e]-mid[i]; x['fwend']=(fw[e]-fw[i])*s
            m60=f[max(0,i-60):i+1]*s; x['back']=np.nanmax(m60)-f[i]*s          # points futures already gave back from the 60 s best
            x['run']=f[i]*s-np.nanmin(f[max(0,i-300):i+1]*s)                    # size of the leg being joined, 5 min
            x['lat']=(f[i]-f[max(tg,0)])*s
            u=f[max(0,i-1800):i+1]*s; x['brk30']=f[i]*s-np.nanmax(u[:-20]) if len(u)>60 else np.nan
        out.append(x)
X=pd.DataFrame(out).set_index('ix'); F=F.join(X); F.to_pickle('ev.pkl') if 0 else F.to_pickle('D:/ApexOptions/research/loss30/agents/10_work/ev.pkl'); print(F.shape,F.a0.isna().sum(),((F.a0/F.ask-1).abs()*100).describe())
