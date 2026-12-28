from sim import *
import pickle
L=fam(); L['exp']=L.dte==0; own=L[L.m].drop_duplicates('sig').set_index('sig')[['net','real_net','reason']].add_prefix('y_'); ts=L[L.book=='ts_c20_9y'].drop_duplicates('sig').set_index('sig')[['real_net']].add_prefix('ts_')
E=L.drop_duplicates('sig').set_index('sig').join(own).join(ts); E['main']=E.y_net.notna(); E=E.sort_values(['day','t_in']).reset_index(drop=True)
rng=np.random.default_rng(10); out=[]; rnd=[]; V=[(s,None) for s in SIB]+[('y',r) for r in RULES]
for r in E.itertuples():
    D=B.day(r.day); k=D.ix[B.key(r)]; s=D.sec(r.t_in); ce=r.rr=='CE'
    P=prep(D,k,s,D.ask[k,s],ce,r.exp,r.strike,r.iv_in if r.iv_in==r.iv_in else 12,r.dte)
    R=[run(P,*v) for v in V]
    if bad(r.day,s,s+max(x[1] for x in R)): R=[(np.nan,0,'')]*len(V)
    out.append(R); c=[]
    for _ in range(400):
        if len(c)>=8: break
        q=int(rng.integers(1500,20400 if r.exp else 21600)); a=D.ask[k,q]
        if not(np.isfinite(a) and a>15 and D.age[k,q]<5) or abs(q-s)<300 or bad(r.day,q,q+5400): continue
        if r.exp and abs((D.spot[q]-r.strike)*(1 if ce else -1)-(D.spot[s]-r.strike)*(1 if ce else -1))>60: continue
        PP=prep(D,k,q,a,ce,r.exp,r.strike,r.iv_in if r.iv_in==r.iv_in else 12,r.dte)
        if PP is None: continue
        c.append(q); rnd.append((r.day,r.exp,[run(PP,*v)[0] for v in V]))
pickle.dump((V,E,out,rnd),open('s1.pkl','wb')); print(len(E),len(rnd))
