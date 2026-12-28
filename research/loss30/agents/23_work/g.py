import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L
import numpy as np,pandas as pd,re,itertools,pickle,json,glob
H='D:/ApexOptions/research/loss30/agents/23_work/'; L30,E16,ALL=L.L30,L.E16,L.ALL; KEY=['2026-11-17','2026-12-01','2026-12-08']
def names():
    o=[]
    for l in open('D:/ApexOptions/research/shadow30/ASSIGN.md',encoding='utf8'):
        m=re.match(r'(\d\d)\. .*\): (.+)',l)
        if m and int(m[1])<=15: o+=[(int(m[1]),b) for b in m[2].split()]
    return o
def ser(pool,days=ALL): return L.acct(pool,days)['days']
def traded(pool,days=ALL): return pd.Series({d:any(L.legs(b,d) for b in pool) for d in days})
def buys(b,days=L30): return [(d,r['rr'],float(r['strike']),r['a']) for d in days for r in L.legs(b,d)]
def share(x,y):
    s=set((d,r,k,a+j) for d,r,k,a in y for j in range(-5,6)); return np.mean([t in s for t in x])
def distinct(bs,keep=()):
    B={b:buys(b) for b in bs}; out=[]; why={}
    for b in list(keep)+[b for b in bs if b not in keep]:
        for o in out:
            l,s=(B[b],B[o]) if len(B[b])<=len(B[o]) else (B[o],B[b])
            if share(s,l)>=.7: why[b]=o; break
        else: out.append(b)
    return out,why
def rep(S,T,lab=''):
    """S=DataFrame days x accounts (% a day), T same shape traded yes/no. Group = equal lakhs."""
    g=S.mean(axis=1); a=T.any(axis=1); k=[d for d in KEY if d in g.index]
    r=dict(what=lab,days=len(g),losing=int((g[a]<=0).sum()),fresh_day=round(g.mean(),2),mid=round(g.median(),1),worst=round(g.min(),1),worst_on=g.idxmin()[5:],
      rs_fresh=int(g.sum()*1000),grow_alone=round(float((1+S/100).prod().mean()),2),grow_shared=round(float((1+g/100).prod()),2))
    lo=np.minimum.accumulate; c=np.r_[1,(1+g/100).cumprod()]; r['deepest_fall']=round(float((c/np.maximum.accumulate(c)-1).min()*100),1)
    for d in k: r['no '+d[5:]]=round(g.drop(d).mean(),2)
    if len(k)==3: r['no 3']=round(g.drop(k).mean(),2)
    r['no best']=round((g.sum()-g.max())/(len(g)-1),2); return r
def tab(R): 
    pd.set_option('display.width',260,'display.max_columns',40,'display.max_rows',200,'display.max_colwidth',60); print(pd.DataFrame(R).to_string(index=False))
