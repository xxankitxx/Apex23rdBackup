from fwd import *
b=base(); 
for nm,fn in (('nifty',sim.fsm),('forward',fsm2)):
    sim.fsm=fn; tot=[]; hit=[]; cp=[]
    for d in sorted(b[b.dte==0].day.unique()):
        D=B.day(d); free=0; R=[]; S=sigs(D,True)
        for i,rr in S:
            if i<free: continue
            k=pick(D,i+1,rr,50,d)
            if k is None: continue
            n,q,w=exitc(D,k,i+1,rr=='CE',True); R.append(n); free=q+60
        y=b[b.day==d]
        for r in y.itertuples():
            s=D.sec(r.t_in); hit.append(any(s-12<=i<=s+1 and x==r.rr for i,x in S)); n,q,w=exitc(D,D.ix[B.key(r)],s,r.rr=='CE',True); cp.append((r.cost,n,abs(q-D.sec(r.t_out))<=5,d))
        tot+=R; print(nm,d,'chain n%d sum %.0f | real n%d sum %.0f'%(len(R),np.nansum(R),len(y),y.cost.sum()))
    c=pd.DataFrame(cp); z=c[c[3]>='2026-11-21']; print(nm,'chain mean %.2f n%d'%(np.nanmean(tot),len(tot)),'trigger found %.0f%%'%(100*np.mean(hit)),'exit copy since21: real %.2f copy %.2f same sec %.0f%%'%(z[0].mean(),z[1].mean(),100*z[2].mean()))
