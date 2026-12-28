from lib import *; import pickle
N=pd.read_pickle(W+'N.pkl'); base=pd.read_pickle(W+'base.pkl'); T=N; P=['apex_edge','spot_orb45']; L=Q.L30
h=lambda t:pd.to_datetime(t+19800,unit='s').strftime('%H:%M:%S')
for b in('orbfade','rev_fbreak'):
    x=walk(N,P+[b]); t=x[(x.book==b)&x.day.isin(L)]; print(b,[(r.day,h(r.t_in),r.rr,round(r.cost,1)) for r in t.itertuples()])
    allb=N[N.book==b]; print('  all own trades',len(allb),'days',allb.day.nunique(),'from',allb.day.min(),'avg %+.2f'%allb.cost.mean())
# hand checks against the tape
def chk(d,book,t0):
    r=T[(T.day==d)&(T.book==book)]; r=r[r.t_in.map(h)==t0].iloc[0]; D=B.day(d); k=D.ix[B.key(r)]; i,j=D.sec(r.t_in),D.sec(r.t_out); bb=D.bid[k,i:j+1]; q=int(np.nanargmax(bb))
    print(d,book,r.src,t0,B.key(r)[21:],'paid ask %.2f'%D.ask[k,i],'best bid %.2f at %s (%+.1f %%)'%(bb[q],h(D.base+i+q),(bb[q]/D.ask[k,i]-1)*100),'sold bid %.2f at %s'%(D.bid[k,j],h(r.t_out)),'net %+.1f'%D.sale(B.key(r),i,j),'record %+.1f'%r.cost,r.reason,'| nifty %.1f -> %.1f'%(D.spot[i],D.spot[j]))
A=T[T.book.isin(['conductor_cy','conductor_four','conductor_f7','conductor_nd','conductor_p1','conductor_av','trial_entry'])&T.day.isin(L)]
print(A.sort_values('cost').groupby('book').head(2)[['day','book','src','rr','strike','t_in','cost','peak_bid','reason']].assign(t_in=lambda x:x.t_in.map(h)).to_string())
for a in(('2026-12-24','ts_c20_9y','11:05:42'),('2026-12-24','spot_orb45','10:00:13'),('2026-12-08','spot_orb45','10:09:01'),('2026-12-21','spot_orb45','10:09:48')): chk(*a)
for r in A.sort_values('cost').groupby('book').head(1).itertuples(): chk(r.day,r.book,h(r.t_in))
R,_=pickle.load(open(W+'R.pkl','rb'))
for k in(('B','p4 rest2'),('C','pp')):
    a=dayv(base[base.day.isin(L)],L); b=dayv(R[k][R[k].day.isin(L)],L); z=sorted(zip(b-a,L,a,b)); print(k,'worst',[(d,round(p),round(q)) for _,d,p,q in z[:4]],'best',[(d,round(p),round(q)) for _,d,p,q in z[-3:]])
x=R[('B','p4 rest2')]; x=x[x.day=='2026-12-08']; print([(h(r.t_in),h(r.t_out),r.book,r.rr,round(r.cost,1)) for r in x.itertuples()])
