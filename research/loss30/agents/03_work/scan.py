import pandas as pd,numpy as np,warnings; warnings.filterwarnings('ignore')
U=pd.read_pickle('U.pkl'); R=pd.concat([pd.read_pickle('raw_0.pkl'),pd.read_pickle('raw_30.pkl')])
U['key']='NIFTY|OPT|'+U.expiry.astype(str)+'|'+U.strike.astype(int).astype(str)+'|'+U.rr; U['ts']=U.t_in.round(2); R['ts']=R.t_in.round(2)
# one row for one purchase (same contract, same second); first-touch and its copies differ only by the sale
U=U.sort_values('cost').drop_duplicates(['day','key','ts']); M=U.merge(R.drop(columns='t_in').drop_duplicates(['day','key','ts']),on=['day','key','ts'],how='left'); print(len(U),len(M),M.w_v.notna().groupby(M.period).agg(['sum','size']))
own=['iv_rise','slip_pct','spread_pct','over_mid_pct','prem30','prem60','prem120','prem300','vs_avg10','pos10','nifty60','entry','minute','delta','dte','fill_delay']
X=M[own+[c for c in M if c[:2] in('w_','e_','s_','a_','c_')]+['trig_str']].copy()
C={}
for c in X:
    v=X[c]
    if not pd.api.types.is_numeric_dtype(v):
        n=pd.to_numeric(v,errors='coerce')
        if n.notna().sum()>=.5*v.notna().sum() and n.notna().any(): v=n
        else:
            for k,m in v.value_counts().items():
                if 60<=m<len(v)*.9: C[(c,'='+str(k)[:25])]=(v==k).to_numpy()
            continue
    v=v.astype(float)
    if v.notna().sum()<600: continue
    if v.nunique()<=6:
        for k,m in v.value_counts().items():
            if 60<=m<len(v)*.9: C[(c,f'={k:g}')]=(v==k).to_numpy()
        continue
    q=np.unique(np.nanpercentile(v,[20,40,60,80])); g=np.where(v.isna(),-1,np.searchsorted(q,v))
    for k in range(len(q)+1):
        m=(g==k)
        if m.sum()>=60: C[(c,f'fifth{k+1}')]=m
K=list(C); A=np.array([C[k] for k in K]).astype(np.float32); print('facts',len({k[0] for k in K}),'cuts',len(K))
days=sorted(M.day.unique()); L=sorted(M.day[M.period=='last30'].unique()); odd=M.day.isin(L[::2]).to_numpy(); even=M.day.isin(L[1::2]).to_numpy(); ear0=(M.period=='early16').to_numpy(); ear=M.day.isin(L[:15]).to_numpy(); h2=M.day.isin(L[15:]).to_numpy(); y=np.clip(M.cost.to_numpy(float),-25,25); print('mean clipped',y.mean(),M.cost.mean())
def s(y):
    o=[]
    for z in(odd,even,ear,h2): n=(A*z).sum(1); o.append(np.where(n>=15,(A*z)@y/np.maximum(n,1),np.nan))
    return np.array(o)
def cnt(S,thr=0): return int(np.nansum((S>thr).all(0)))
S=s(y); mn=np.min(S,0); rng=np.random.default_rng(3); null=[];nm=[]; code=M.day.astype('category').cat.codes.to_numpy(); 
o0=np.argsort(code,kind='stable')
for _ in range(300):
    p=np.lexsort((rng.random(len(y)),code)); yy=np.empty_like(y); yy[o0]=y[p]; Z=s(yy); null.append(cnt(Z)); nm.append(np.nanmax(np.min(Z,0)))
print('cuts above zero after cost on odd, even, half1, half2:',cnt(S),'| shuffled inside the day: median',np.median(null),'90 %',np.percentile(null,90),'share>=ours',np.mean(np.array(null)>=cnt(S)))
print('best worst-of-three',np.nanmax(mn),'| shuffled median',np.median(nm),'share>=ours',np.mean(np.array(nm)>=np.nanmax(mn)))
ix=np.argsort(-np.nan_to_num(mn,nan=-9))[:25]
for i in ix: m=A[i]>0; print(K[i],'n',int(m.sum()),'odd %.2f even %.2f half1 %.2f half2 %.2f'%tuple(S[:,i]),'EARLY16 %.2f (%d)'%((y[m&ear0].mean() if (m&ear0).any() else 0),(m&ear0).sum()),'normal days %.2f (%d)'%(y[m&(M.dte!=0).to_numpy()].mean() if (m&(M.dte!=0).to_numpy()).any() else 0,(m&(M.dte!=0).to_numpy()).sum()),'days',M.day[m].nunique())
for a,b,n in((0,1,'odd->even'),(1,0,'even->odd'),(2,3,'half1->half2'),(3,2,'half2->half1')):
    j=np.argsort(-np.nan_to_num(S[a],nan=-9))[:20]; print('best 20 cuts chosen',n,'there',round(float(S[a,j].mean()),2),'judged',round(float(np.nanmean(S[b,j])),2),'cost of all there',round(float(y[(odd,even,ear,h2)[b]].mean()),2))
# normal days alone
M.drop(columns=[c for c in M if c[:2] in('a_','c_','s_','e_')]).to_pickle('M.pkl')
nz=(M.dte!=0).to_numpy(); odd&=nz; even&=nz; ear&=nz; h2&=nz; S=s(y); null=[]
for _ in range(200):
    p=np.lexsort((rng.random(len(y)),code)); yy=np.empty_like(y); yy[o0]=y[p]; null.append(cnt(s(yy)))
print('NORMAL DAYS: cuts',cnt(S),'shuffled median',np.median(null),'share>=ours',np.mean(np.array(null)>=cnt(S)))
