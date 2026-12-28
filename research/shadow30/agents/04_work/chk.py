from lib import *
E=dist(); E['has']=E.lv.notna(); print(E.groupby(['ep','has']).size()); bad=[];n=0
for r in E.itertuples():
    D=B.day(r.day) if r.day in B.days() else None
    if D is None or r.key not in D.ix: continue
    d=1 if r.rr=='CE' else -1; i=D.sec(r.t_in); q=rebuilt(D,i,d)
    if r.lv is not None:
        n+=1; a=[round(x[0],1) for x in r.lv][:3]; b=[round(x[0],1) for x in q][:3]
        if len(a)!=len(b) or max(abs(np.array(a)-np.array(b)))>1.5: bad.append((r.day,B.day(r.day).day,a,b))
print('levels compared',n,'differ',len(bad)); [print(x) for x in bad[:12]]
# simulator against the recorded trades of each book
pm={'spot_dual_rg':RG,'spot_dual':RG,'spot_dual_lvl':LVL,'lvl_trail':LT,'lvl_trail_be':dict(LT,be=(8,2)),'lvl_trail_re':dict(LT,maxhold='x')}
R=raw(); R=R[R.t_out.notna()&R.day.isin(B.days())]
for b,p in pm.items():
    x=R[R.book==b]; a=[]
    for r in x.itertuples():
        D=B.day(r.day)
        if r.key not in D.ix: continue
        q=dict(p); 
        if q.get('maxhold'): q['maxhold']=600 if r.dte_in==0 else None
        rr=r._replace(lv_ahead=r.lv_ahead); o=type('o',(),dict(day=r.day,key=r.key,rr=r.rr,t_in=r.t_in,entry=r.entry,pb=r.pb,lv=r.lv_ahead)); v,s,w=run(o,q); k=D.ix[r.key]; i,j=D.sec(r.t_in),D.sec(r.t_out)
        a.append((r.day,r.time_in,s-j,v-((D.bid[k,j]/D.ask[k,i]-1)*100-.3),w,r.reason[:40]))
    a=pd.DataFrame(a,columns='day t ds dv w reason'.split()); print(b,len(a),'sold within 5 s: %.0f %%'%(100*(a.ds.abs()<=5).mean()),'mean diff %.3f'%a.dv.mean(),'mean abs %.2f'%a.dv.abs().mean())
    if b in('lvl_trail','spot_dual_lvl'): print(a[a.ds.abs()>5].head(14).to_string())
