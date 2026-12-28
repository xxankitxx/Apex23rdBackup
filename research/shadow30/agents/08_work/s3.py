from lib8 import *
import warnings; warnings.simplefilter('ignore')
T=pd.concat([Q.t30(),Q.early()]); rng=np.random.default_rng(8)
def chain(D,E,rule=None):
    """E: list of (s,k,ce,K,exp,iv,dte,expiry). One position at a time. rule: None, ('Q',N), ('T',x), ('O',maxsec), ('H',minutes)"""
    out=[]; free=0
    i=0; E=sorted(E); extra=0; skipped=0
    while i<len(E):
        s,k,ce,K,exp,iv,dte,xp,cost=E[i]; i+=1
        if s<free: skipped+=1; continue
        e=D.ask[k,s]
        if not e>0: continue
        x=ex(prep(D,k,s,e,ce,exp,K,iv,dte),rule if rule and rule[0] in 'QT' else None)
        if x is None: continue
        out.append((s,x[0],x[3],x[2],0)); free=s+x[1]+1
        nxt=E[i][0] if i<len(E) else 10**9
        if rule and rule[0]=='O' and exp and x[2]=='SL' and x[1]<=rule[1]:
            q=free+1; itm=(D.spot[s]-K)*(1 if ce else -1)
            if q<20400:
                f=find(D,q,not ce,itm,xp)
                if f:
                    y=ex(prep(D,f[1],q,D.ask[f[1],q],not ce,exp,f[2],iv,dte))
                    if y: out.append((q,y[0],y[3],y[2],1)); free=q+y[1]+1; extra+=1
        if rule and rule[0]=='H' and x[2]=='FLOOR':
            pk=np.nanmax(D.bid[k,s+1:free]); b=D.bid[k,free+1:min(free+rule[1]*60,20400 if exp else 21600,nxt)]
            h=np.flatnonzero(b>pk)
            if len(h):
                q=free+1+int(h[0])+1
                if D.ask[k,q]>0 and D.age[k,q]<8:
                    y=ex(prep(D,k,q,D.ask[k,q],ce,exp,K,iv,dte))
                    if y: out.append((q,y[0],y[3],y[2],1)); free=q+y[1]+1; extra+=1
    return out
RULES8=[('Q',60),('Q',90),('Q',120),('O',99999),('O',180),('H',5),('H',15),('H',30),('T',5),('T',7),('T',10)]
def ent(D,g):
    r=[]
    for t in g.itertuples():
        k=D.ix.get(B.key(t)); s=D.sec(t.t_in)
        if k is None or bad(D.day,s,D.sec(t.t_out)): continue
        r.append((s,k,t.rr=='CE',t.strike,t.dte==0,t.iv_in if t.iv_in==t.iv_in else 12,t.dte,t.expiry,t.cost))
    return r
res={}; rnd={}
Y=T[T.book=='c20_9y']
for d,g in Y.groupby('day'):
    D=B.day(d); E=ent(D,g)
    for R in [None]+RULES8:
        for o in chain(D,E,R): res.setdefault(R,[]).append((d,)+o+(E[0][4] if E else 0,))
    # random control: 4 copies of the day, same number of entries, random second, random side, same expiry
    for c in range(4):
        ER=[]
        for s,k,ce,K,exp,iv,dte,xp,_ in E:
            itm=(D.spot[s]-K)*(1 if ce else -1)
            for _ in range(20):
                q=int(rng.integers(1500,20400 if exp else 21600)); cc=bool(rng.integers(0,2)); f=find(D,q,cc,itm,xp)
                if f and not bad(d,q,q+5400): ER.append((q,f[1],cc,f[2],exp,iv,dte,xp,0)); break
        for R in [None]+RULES8:
            for o in chain(D,ER,R): rnd.setdefault(R,[]).append((d+'#%d'%c,)+o+(E[0][4] if E else 0,))
C=['day','t_in','cost','peak_bid','why','added','exp']
res={k:pd.DataFrame(v,columns=C) for k,v in res.items()}; rnd={k:pd.DataFrame(v,columns=C) for k,v in rnd.items()}
pickle.dump((res,rnd),open('s3.pkl','wb'))
o=res[None]; print('sim old',len(o),o.cost.mean(),'real',Y.cost.mean(),len(Y))
