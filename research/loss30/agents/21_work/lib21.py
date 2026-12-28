import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, numpy as np, pandas as pd
W='D:/ApexOptions/research/loss30/agents/21_work/'
def dayres(pool,G,d):
    """G[(book,day)] = list of (a,z,cost). returns list of (cost, pool index, a, z)"""
    S=sorted((x[0],n,x) for n,b in enumerate(pool) for x in G.get((b,d),())); f=-1; o=[]
    for a,n,x in S:
        if a<f: continue
        o.append((x[2],n,a,x[1])); f=x[1]
    return o
def comp(o): 
    m=1.
    for x in o: m*=1+x[0]/100
    return (m-1)*100
def stats(day,ntr,nlost,sumc):
    g=np.asarray(day,float); t=np.asarray(ntr)>0
    return dict(days=len(g),losing_days=int(((g<=0)&t).sum()),idle=int((~t).sum()),trades=int(np.sum(ntr)),lost=int(np.sum(nlost)),avg_trade=round(np.sum(sumc)/max(1,np.sum(ntr)),2),avg_day=round(g.mean(),2),mid=round(np.median(g),2),worst=round(g.min(),1),no_best3=round(np.sort(g)[:-3].mean(),2),growing=round(float(np.prod(1+g/100)),3))
