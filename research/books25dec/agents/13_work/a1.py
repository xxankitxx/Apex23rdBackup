from lib import *
d=sales(); out=[]
HS=(300,600,1800)
for day,g in d.groupby('day'):
    D=B.day(day); bad=np.zeros(B.N+1,bool)
    for a,b in BADW.get(day,[]): bad[a:b]=1
    cb=np.r_[0,np.cumsum(bad)]; C={}
    for r in g.itertuples():
        k=D.ix.get(B.key(r))
        if k is None: continue
        if k not in C:
            b=D.bid[k].astype(float); b[~(b>0)]=np.nan; ok=(D.age[k]<=15)&np.isfinite(b); cs=np.r_[0,np.cumsum(np.nan_to_num(b))]; f={}
            s=np.arange(B.N)
            for h in HS:
                e=s+h; v=(e<=END)&(s>=START); e2=np.minimum(e,B.N-1); v&=ok&ok[e2]&(cb[np.minimum(e2+1,B.N)]-cb[s]==0)
                en=np.where(v,(b[e2]/b-1)*100,np.nan); av=np.where(v,((cs[e2+1]-cs[s+1])/h/b-1)*100,np.nan); f[h]=(en,av)
            C[k]=(b,f)
        b,f=C[k]; i,j=D.sec(r.t_in),D.sec(r.t_out)+1
        if not START<=j<B.N: continue
        o=dict(exp=r.expiry,day=day,book=r.book,fam=r.fam,why=r.why,dte=r.dte,rr=r.rr,strike=r.strike,t_in=r.t_in,t_out=r.t_out,entry=r.entry,ret=r.ret,hold=(j-i)/60,base=b[j])
        for h in HS:
            en,av=f[h]; m=h//60; o[f'e{m}']=en[j]; o[f'a{m}']=av[j]
            o[f'ce{m}']=np.nanmean(en); o[f'ca{m}']=np.nanmean(av); q=slice(max(i,START),None); o[f'de{m}']=np.nanmean(en[q]) if np.isfinite(en[q]).any() else np.nan
        w=b[j:min(j+1800,END)]; o['hi30']=(np.nanmax(w)/b[j]-1)*100 if len(w) else np.nan
        out.append(o)
x=pd.DataFrame(out); x.to_pickle('a1.pkl')
