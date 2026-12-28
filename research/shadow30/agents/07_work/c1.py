from sim import *
b=base(); rows=[]; out=[]
print('early days',b[b.day<Q.L30[0]].day.unique())
for d,g in b.groupby('day'):
    D=B.day(d); S=sigs(D,g.dte.iloc[0]==0) if g.dte.iloc[0]==0 else []
    for r in g.itertuples():
        k=D.ix[B.key(r)]; s=D.sec(r.t_in); n,q,w=exitc(D,k,s,r.rr=='CE',r.dte==0); m=[x for x,y in S if s-15<=x<=s and y==r.rr]
        out.append((d,r.dte,r.reason.replace('COUNCIL ',''),w,r.cost,n,q-D.sec(r.t_out),bool(m),D.spot[s]-r.strike if r.rr=='CE' else r.strike-D.spot[s]))
o=pd.DataFrame(out,columns='day dte why w real copy dt sig itm'.split())
for n,x in (('exp',o[o.dte==0]),('norm',o[o.dte>0])):
    for nm,z in (('since21',x[x.day>='2026-11-21']),('before',x[x.day<'2026-11-21'])): print(n,nm,len(z),'real %.2f copy %.2f same sign %.0f%% abs dt<=5s %.0f%% trigger rebuilt %.0f%%'%(z.real.mean(),z.copy.mean() if 0 else z['copy'].mean(),100*((z.real>0)==(z['copy']>0)).mean(),100*(z.dt.abs()<=5).mean(),100*z.sig.mean()),'itm med',z.itm.median())
print(pd.crosstab(o[o.dte==0].why,o[o.dte==0].w))
# full chain from rebuilt trigger on expiry days
for d in sorted(b[b.dte==0].day.unique()):
    D=B.day(d); free=0; R=[]
    for i,rr in sigs(D,True):
        if i<free: continue
        k=pick(D,i+1,rr,50,d)
        if k is None: continue
        n,q,w=exitc(D,k,i+1,rr=='CE',True); R.append(n); free=q+60
    y=b[b.day==d]; print(d,'chain n%d sum %.0f | real n%d sum %.0f'%(len(R),np.nansum(R),len(y),y.cost.sum()))
