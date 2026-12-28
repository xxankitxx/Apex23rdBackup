from c import *
import time; t0=time.time()
T=load(); A=[t for t in T if t.acct]; S=[t for t in A if t.scr]; P=[t for t in T if t.pair]
W=lambda x:sum(t.net>0 for t in x)
print('account',len(A),'won',W(A),'sum',round(sum(t.net for t in A),2),'| screened',len(S),'won',W(S),'lost',len(S)-W(S),'| pair',len(P),W(P),'days',len({t.day for t in P}),'pair&account',sum(t.acct for t in P))
fr=[t for t in S if t.m[0]<0]; print('first red',len(fr),'won',W(fr),'of',W(S),'lost',len(fr)-W(fr)); print('median first % win,loss',[round(float(np.median([100*t.m[0]/t.V for t in S if (t.net>0)==w])),3) for w in (True,False)])
print('all 334 first negative',sum(len(t.m)>0 and t.m[0]<0 for t in A))
# full size within 5 s
z=[(t,t.m[np.flatnonzero(t.full)[0]]) for t in S if t.full.any() and t.mt[np.flatnonzero(t.full)[0]]<=5]; print('full in 5 s',len(z),'win red/total',sum(t.net>0 and m<0 for t,m in z),sum(t.net>0 for t,m in z),'loss',sum(t.net<=0 and m<0 for t,m in z),sum(t.net<=0 for t,m in z))
for h in (5,15,30,60,120,300,600):
    x=[(t,mark(t,h,False)) for t in S]; x=[(t,v) for t,v in x if v is not None]; print(h,'neg won/total',sum(t.net>0 and v<0 for t,v in x),sum(v<0 for t,v in x),'nonneg',sum(t.net>0 and v>=0 for t,v in x),sum(v>=0 for t,v in x))
X=[(t,mark(t,60,True)) for t in S]; X=[(t,v) for t,v in X if v is not None]
for lab,Z in (('red',[z for z in X if z[1]<0]),('not red',[z for z in X if z[1]>=0])):
    c=[(t.day,t.net-v) for t,v in Z]; r=days(c); print(lab,len(Z),'won',sum(t.net>0 for t,v in Z),'better',sum(t.net>v for t,v in Z),'median % ',round(float(np.median([100*(t.net-v)/t.V for t,v in Z])),2),'sum',round(sum(v for _,v in c)),'range',r[0].round(),'mean % range',days([(t.day,100*(t.net-v)/t.V) for t,v in Z])[1].round(2),'days',r[2])
# losers path split
Lz=[t for t in S if t.net<=0]; ng=[t for t in Lz if not (t.m>0).any()]; big=[t for t in Lz if t.g.max()>=5]; sm=[t for t in Lz if (t.m>0).any() and t.g.max()<5]
print('losers',len(Lz),'never',len(ng),'small',len(sm),'big',len(big),'overlap',len(set(ng)&set(big)),'>=10',sum(t.g.max()>=10 for t in Lz),'big with full',sum((t.g[t.full]>=5).any() for t in big),'full>0',sum((t.m[t.full]>0).any() for t in Lz))
print('sums lakh',[round(sum(t.net for t in q)/1e5,2) for q in (ng,sm,big)])
print(round(time.time()-t0,1),'s')
