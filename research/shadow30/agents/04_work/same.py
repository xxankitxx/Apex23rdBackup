from sets import *; import lib,time
X=pd.read_pickle(W+'tape.pkl'); E=dist(BK); E=E[E.day.isin(B.days())].head(80); bad=n=0; T=time.time()
for r in E.itertuples():
    D=B.day(r.day)
    if r.key not in D.ix: continue
    q=X[(X.day==r.day)&(X.key==r.key)&(X.t_in==r.t_in)].iloc[0]; d=1 if r.rr=='CE' else -1; i=D.sec(r.t_in); lv=[tuple(a) for a in r.lv] if r.lv is not None else rebuilt(D,i,d)
    for (b,nm),(p,L) in settings(lv,float(spot(r.day)[i]),d,r.pb,r.dte==0).items():
        j,w=leave(spot(r.day),prem(r.day,D.ix[r.key]),i,r.entry,d,r.pb,L,p,tol=.6,L0=level0(r.why)); n+=1; bad+=abs(net(D,D.ix[r.key],i,j)[0]-q[f'{b}:{nm}'])>.01
print('checked',n,'differ',bad,time.time()-T)
