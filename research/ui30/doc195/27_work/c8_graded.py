# agent 08: what the level row does to the six-row reading, straight from the recorded rows (held, not paused). My own arithmetic.
import hdr; from hdr import *
import pickle; import numpy as np
from collections import Counter
B=[15,20,30,12,15,8]
Z=[]
for dd in("23","24"):
    E=pickle.load(open(f"ev{dd}.pkl","rb"))
    if dd=="23": e=next(r for r in E if r[6] and not r[7] and r[10]); print("reading",e[15]); print("detail",e[16])
    for r in E:
        if not r[6] or r[7] or r[10] is None or r[15] is None: continue
        q=[(d[1] or 0) for d in r[16]] if len(r[16][0])>3 else [(d[0] or 0) for d in r[16]]
        p=[(d[3] or 0) for d in r[16]] if len(r[16][0])>3 else [(d[2] or 0) for d in r[16]]
        cov=sum(b*x for b,x in zip(B,q));net=sum(p);c4=15*q[4];p4=p[4]
        Z.append((dd,net,cov,p4,c4,r[15],r[0]))
print("rows",len(Z)); print("words",Counter(str(z[5][3]) if len(z[5])>3 else str(z[5]) for z in Z).most_common(8))
net,cov,p4,c4=[np.array([z[i] for z in Z],float) for i in(1,2,3,4)]
rn=np.array([z[5][0] if z[5][0] is not None else np.nan for z in Z],float); print("my net against the recorded one, largest gap",np.nanmax(np.abs(net-rn)).round(4))
g=np.array([bool(z[5][2]) for z in Z]); print("graded seconds",int(g.sum()),"| of them under 75 covered without this row",int((g&(cov-c4<75-1e-9)).sum()))
a=np.clip(net/np.minimum(cov,100),-1,1);b=np.clip((net-p4)/np.maximum(np.minimum(cov-c4,100),1e-9),-1,1);k=cov>=25
print("rows with 25 or more covered",int(k.sum()),"| size of the balance without the row, with it (middle)",np.median(abs(b[k])*100).round(1),np.median(abs(a[k])*100).round(1),"| nearer zero with it",round(100*np.mean(abs(a[k])<abs(b[k])),1),"%")
t=100*np.abs(a-b)[k]/9; print("moves the one total, middle and most, all nine answering",np.median(t).round(2),t.max().round(2),"| only five answering",(np.median(t)*9/5).round(2),(t.max()*9/5).round(2))
