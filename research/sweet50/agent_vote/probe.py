import sys; sys.path[:0]=['D:/ApexOptions/research/sweet50','D:/ApexOptions/research/sweet50/agent_vote']; import bench, numpy as np
from fam import fam
from collections import defaultdict
P=bench.load(); rows=defaultdict(list)
F0="same5 opp5 same15 opp15 fs15 fo15 fnet15 lsame lopp lfs lfo lfnet lshare agree_same agree_other breadth sec_same sec_opp fsnew first_same_min done_same_win done_opp_win mvote".split()
for di,d in enumerate(P['days']):
    D=P['data'][d]; ops=D['ops']; fin=D['fin']
    for t,g in D['groups']:
        for r in g:
            f=fam(r[1])
            if f not in('c20','t28','level','pull','break','mom','thrust','spot_ft_prem10','minute','dc12') : continue
            if f in('minute','dc12') and (r[0]%7): continue
            rec=[x for x in ops if t-900<=x.i<t]; rr=r[2]
            s5=[x for x in rec if x.i>=t-300]; L=[ops[q] for q in range(len(ops)) if ops[q].i<t and D['ends'][q]>t]
            FS={fam(x.book) for x in rec if x.rr==rr}; FO={fam(x.book) for x in rec if x.rr!=rr}
            A={fam(x.book) for x in L if x.rr==rr}; O={fam(x.book) for x in L if x.rr!=rr}
            ls=sum(x.rr==rr for x in L); lo=len(L)-ls
            dn=[x for x in fin if t-2700<x.o<=t]; ds=[x.r>0 for x in dn if x.rr==rr]; do=[x.r>0 for x in dn if x.rr!=rr]
            mv=[x for x in rec if fam(x.book) in('minute','fswitch','chooser')]; 
            v=[sum(x.rr==rr for x in s5),sum(x.rr!=rr for x in s5),sum(x.rr==rr for x in rec),sum(x.rr!=rr for x in rec),len(FS),len(FO),len(FS)-len(FO),ls,lo,len(A),len(O),len(A)-len(O),ls/(ls+lo) if ls+lo else .5,
             r[5].get('agree_same') or 0,r[5].get('agree_other') or 0,(r[5].get('breadth_dir') or 0),sum(x[2]==rr for x in g),sum(x[2]!=rr for x in g),0 if f in FS else 1,min([ (t-x.i)/60 for x in rec if x.rr!=rr] or [15]),np.mean(ds) if ds else .5,np.mean(do) if do else .5,sum(1 if x.rr==rr else -1 for x in mv)]
            rows['apex' if r[1]=='apex_edge' else 'orb45' if r[1]=='spot_orb45' else f].append((di,float(r[3][0]),float(r[3][4]),v))
import pickle; pickle.dump((F0,dict(rows)),open('D:/ApexOptions/research/sweet50/agent_vote/probe.pkl','wb'))
for k,R in rows.items():
    y=np.array([x[1] for x in R]); h=np.array([x[0]<15 for x in R]); X=np.array([x[3] for x in R],float); print('==',k,len(R),f"{y.mean():+.1f}")
    for j,n in enumerate(F0):
        c=X[:,j]; m=np.median(c); hi=c>m; 
        if hi.sum()<5 or (~hi).sum()<5: hi=c>=m
        if hi.sum()<5 or (~hi).sum()<5: continue
        f=lambda q:f"{y[q].mean():+5.1f}({100*(y[q]>0).mean():2.0f}%,{q.sum()})" if q.any() else '-'
        w=lambda q:y[q].mean() if q.any() else 0
        d1,d2=w(hi&h)-w(~hi&h),w(hi&~h)-w(~hi&~h)
        print(f"  {n:14} med {m:5.1f} high {f(hi)} low {f(~hi)} halves diff {d1:+5.1f} {d2:+5.1f}", '**' if d1*d2>0 and min(abs(d1),abs(d2))>1 else '')
