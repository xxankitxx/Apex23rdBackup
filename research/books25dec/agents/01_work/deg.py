"""Why do the two sources disagree? Same recorded Pullback signals, bracket exits: A true bid/ask seconds, B true last prices, C last prices squeezed to minute bars and rebuilt as in the two-year data."""
import sys,importlib.util,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
import lab; B=lab.B
q=importlib.util.spec_from_file_location('b10','D:/ApexOptions/research/live24dec/agents/10_work/bench.py'); b=importlib.util.module_from_spec(q); q.loader.exec_module(b)
S=[('base',0,0)]+[(n,x,t) for n in('R1','R2') for x in(1,2,3) for t in(30,60)]+[('R4',1,60),('wait',0,15),('wait',0,30),('wait',0,60)]
d=pd.read_pickle('rows.pkl'); r=d[(d.kind=='real')&(d.ep=='SPOT-PULLBACK')&(d.s==('base',0,0))].copy(); r['b']=r.i//10; r['e']=(r.g=='apex_edge'); r=r.sort_values('e',ascending=False).drop_duplicates(['day','rr','K','b'])
T=B.trades(); X={(a.day,a.rr,a.strike,int(a.t_in-B.day(a.day).base)):B.key(a) for a in T[T.book.str.contains('apex_edge|edge_bracket|spot_pb45|t28_')].sort_values('day').itertuples()}
class F: pass
def net(P,s,j,p):
    t=min(j+1800,lab.END); z=P[j+1:t+1]/p-1; g=np.flatnonzero((z>=.2)|(z<=-.1)); 
    if len(g): z0=z[g[0]]; return (20. if z0>0 else -10.)-.51 if s=='C' else 100*z0-.51
    return 100*(P[t]/p-1)-.51
O=[]
for day,x in r.groupby('day'):
    D=B.day(day); sp=D.spot
    for t in x.itertuples():
        k=D.ix[X[(day,t.rr,t.K,t.i)]]; sg=1 if t.rr=='CE' else -1; L=D.ltp[k].astype(float); a=900; Q=L[a:a+375*60].reshape(375,60); s=sp[a:a+375*60].reshape(375,60).astype(float)
        z=(s[:,0]-t.K)/150; dl=1/(1+np.exp(-1.7*z)); dl=dl if t.rr=='CE' else dl-1
        C=L.copy(); C[a:a+375*60]=b.sim.rebuild(Q[:,0],np.nanmax(Q,1),np.nanmin(Q,1),Q[:,-1],s,dl).ravel()
        row=dict(day=day,edge=t.e)
        for nm,P in(('A',None),('B',L),('C',C)):
            G=F(); G.spot=sp
            if P is None: G.ask,G.bid,G.ltp=D.ask,D.bid,D.ltp; kk=k
            else: G.ask=G.bid=G.ltp=P[None]; kk=0
            for u in S:
                f=lab.fill(G,kk,t.i,sg,u); row[nm,u]=0. if f is None else (lab.walk(G,k,*f)[1] if nm=='A' else net(P,nm,f[0],f[1]))
        O.append(row)
o=pd.DataFrame(O); o.to_pickle('deg.pkl'); rng=np.random.default_rng(3)
def ci(c,day):
    g=pd.DataFrame(dict(c=c,d=day)).groupby('d').c.agg(['sum','count']).to_numpy(); i=rng.integers(0,len(g),(2000,len(g))); q=g[i,0].sum(1)/g[i,1].sum(1); return '%+.2f (%+.2f to %+.2f)'%(c.mean(),*np.percentile(q,[2.5,97.5]))
for nm,x in(('all distinct pullback signals',o),('apex_edge only',o[o.edge])):
    x=x.dropna(); print('\n',nm,len(x),x.day.nunique(),'base',[round(x[m,S[0]].mean(),2) for m in'ABC'])
    dd=sorted(o.day.unique()); od=x.day.isin(dd[::2])
    for u in S[1:]: print(f"{str(u):15}",' | '.join(m+' '+ci(x[m,u]-x[m,S[0]],x.day) for m in'ABC'),'| A odd %+.2f even %+.2f'%((x['A',u]-x['A',S[0]])[od].mean(),(x['A',u]-x['A',S[0]])[~od].mean()))
