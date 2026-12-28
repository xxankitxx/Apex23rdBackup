from c1 import *; import tools as L
F=L.facts(); F=F[(F.spread_pct.notna())].copy(); F['tin']=F.t_in.round(); U=F.drop_duplicates(['day','rr','strike','expiry','tin'])[['day','rr','strike','expiry','tin','t_in']]; R=[]
for d,x in U.groupby('day'):
    D=B.day(d); f=W.fwd(D); sp=D.spot; mm={}
    m=lambda a,i,j:(lambda v:v[np.isfinite(v)].mean() if np.isfinite(v).any() else np.nan)(a[max(0,i):j])
    for r in x.itertuples():
        s=D.sec(r.t_in); ke=B.key(r)
        if ke not in D.ix or s<600: continue
        k=D.ix[ke]; ce=r.rr=='CE'; dt=(pd.Timestamp(r.expiry)-pd.Timestamp(d)).days; T=lambda i:(dt*86400+(23400-i))/86400/365
        if k not in mm: mm[k]=np.where((D.bid[k]>0)&(D.ask[k]>0),(D.bid[k]+D.ask[k])/2,np.nan)
        mid=mm[k]; g=1 if ce else -1; S=m(sp,s-3,s+1); o={}
        for w in (60,180,300):
            v=iv(m(mid,s-w-10,s-w+10),m(sp,s-w-10,s-w+10),float(r.strike),T(s-w),ce); o[f'over{w}']=(D.ask[k,s]/bs(S,float(r.strike),T(s),v,ce)-1)*100 if v==v else np.nan
        o['basis3']=g*((m(f,s-3,s+1)-S)-(m(f,s-190,s-170)-m(sp,s-190,s-170))); R.append((d,r.rr,r.strike,r.expiry,r.tin,*o.values()))
R=pd.DataFrame(R,columns=['day','rr','strike','expiry','tin','over60','over180','over300','basis3']); F=F.merge(R,on=['day','rr','strike','expiry','tin'],how='left')
F[['day','book','rr','strike','expiry','t_in','t_out','cost','how','period','trade','minute','peak_bid','over60','over180','over300','basis3']].to_pickle('over.pkl'); print(len(F),F.over180.isna().mean())
