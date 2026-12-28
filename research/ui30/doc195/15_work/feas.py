"""Counts only, no outcomes: how many starts, levels, kinds, distances, and how many ordinary prices can be found."""
from lib15 import *
from collections import Counter
C=Counter(); D=[]; t0=time.time(); K=Counter(); multi=Counter(); per=Counter()
for day in DAYS:
    rs=rows(day)
    if not rs: continue
    C['rows with levels record']+=len(rs); st=spaced(rs); C['spaced']+=len(st); d=Day(day)
    for key,t,book,row,px,sup,res in st:
        o=d.opt(key)
        if o is None: C['no contract']+=1; continue
        sec=int(math.floor(t))-d.base; s=start(o,sec)
        if s is None: C['minute before not usable']+=1; continue
        m,w,sp,v=s
        if abs(m/px-1)>.03: C['price differs over 3%']+=1; continue
        C['usable starts']+=1; per[(day,key)]+=1
        allv=[x[0] for x in sup+res]
        for side,sg,L in (('support',1,sup),('resistance',-1,res)):
            if not L: C['no level on side']+=1; continue
            z=L[0][0]; dist=sg*(m-z)/w
            if dist<1.5: C['too close']+=1; continue
            C['barriers']+=1; labs=[x[1] for x in L if abs(x[0]-z)<.001]; ks=sorted({kind(x) for x in labs}); K[(kind(L[0][1]))]+=1; multi[len(ks)]+=1; multi['+'.join(ks)]+=1
            early=sec<1800
            def clear(p):
                """not within 1.5 widths of a recorded level or of the purchase price, and inside the part of the list that is complete"""
                if any(abs(p-x)<CLEAR*w-1e-9 for x in allv+[px]): return False
                if p<m and len(sup)>=4 and p<sup[3][0]: return False
                if p>m and len(res)>=4 and p>res[3][0]: return False
                return p>.5
            mir=m+sg*dist*w; B=clear(mir); A=None
            for dl in (1.5,2.,2.5,3.):
                if dist-dl<1.5: break
                if clear(m-sg*(dist-dl)*w) and clear(m-sg*(dist+dl)*w): A=dl; break
            D.append((dist,B,A or 0,side=='support',early and 'opening' in ks,len(sup if sg==1 else res)))
print(dict(C)); print('kind by first label',dict(K)); print('names at the same price',dict(multi)); D=np.array(D,float)
print('distance quantiles',np.round(np.quantile(D[:,0],[.05,.1,.25,.5,.75,.9,.95]),2)); print('mirror clear',D[:,1].mean(),'A possible',(D[:,2]>0).mean(), 'opening before 09:30',D[:,4].sum())
for a,b in ((1.5,3),(3,4),(4,6),(6,10),(10,20),(20,999)):
    q=(D[:,0]>=a)&(D[:,0]<b); print(a,b,int(q.sum()),'mirror clear',round(D[q,1].mean(),2),'A',round((D[q,2]>0).mean(),2))
v=np.array(list(per.values())); print('starts per option-day',np.quantile(v,[.1,.25,.5,.75,.9]),len(v)); print(f'{time.time()-t0:.0f}s')
