from c import *
T=load(); S=[t for t in T if t.acct and t.scr]; P=[t for t in T if t.pair]
pairset={(t.day,t.r['key'],int(t.ti)) for t in P}
def inpair(t): return any((t.day,t.r['key'],int(t.ti)+d) in pairset for d in (-2,-1,0,1,2))
X=[(t,mark(t,60,True)) for t in S]; R=[(t,v) for t,v in X if v is not None and v<0]; N=[(t,v) for t,v in X if v is not None and v>=0]
a=[z for z in R if inpair(z[0])]; b=[z for z in R if not inpair(z[0])]
print('of the 80: also taken by a live book',len(a),'won',sum(t.net>0 for t,_ in a),round(sum(t.net-v for t,v in a)),'| others',len(b),'won',sum(t.net>0 for t,_ in b),round(sum(t.net-v for t,v in b)))
print('  the 13 by source',[(t.day,t.r['time_in'],t.r.get('src'),t.book,round(v),round(t.net)) for t,v in a])
# persistence, four definitions
for nm,f in (('every top-bid reading red',lambda t:(t.m[t.mt<=60]<0).all()),('every full-size reading red',lambda t:(t.m[(t.mt<=60)&t.full]<0).all()),('red at last 30 s of top bid',lambda t:(t.m[(t.mt<=60)&(t.mt>30)]<0).all()),('>=90 % of readings red',lambda t:(t.m[t.mt<=60]<0).mean()>=.9)):
    y=[z for z in R if f(z[0])]; n=[z for z in R if not f(z[0])]
    d1=[(t.day,1.*(t.net<=0),1) for t,_ in y]; d0=[(t.day,1.*(t.net<=0),0) for t,_ in n]
    al=d1+d0; k=sorted({z[0] for z in al}); idx={d:i for i,d in enumerate(k)}; M=np.zeros((len(k),4))
    for d,l,g in al: M[idx[d],0 if g else 2]+=l; M[idx[d],1 if g else 3]+=1
    r=np.random.default_rng(1).integers(0,len(k),(20000,len(k))); Z=M[r].sum(1); df=100*(Z[:,0]/Z[:,1]-Z[:,2]/Z[:,3])
    print(f'{nm}: {len(y)} lost {sum(t.net<=0 for t,_ in y)} | other {len(n)} lost {sum(t.net<=0 for t,_ in n)} | diff {100*(np.mean([l for _,l,_ in d1])-np.mean([l for _,l,_ in d0])):.0f} points, range {np.nanpercentile(df,2.5):.0f} to {np.nanpercentile(df,97.5):.0f}')
# sign and what follows
def diff(A,B,f):
    al=[(t.day,f(t,v),1) for t,v in A]+[(t.day,f(t,v),0) for t,v in B]; k=sorted({z[0] for z in al}); idx={d:i for i,d in enumerate(k)}; M=np.zeros((len(k),4))
    for d,l,g in al: M[idx[d],0 if g else 2]+=l; M[idx[d],1 if g else 3]+=1
    r=np.random.default_rng(2).integers(0,len(k),(20000,len(k))); Z=M[r].sum(1); df=Z[:,0]/Z[:,1]-Z[:,2]/Z[:,3]
    m=M.sum(0); return round(m[0]/m[1]-m[2]/m[3],3),np.nanpercentile(df,[2.5,97.5]).round(2)
print('won, red less not red',diff(R,N,lambda t,v:100.*(t.net>0)),'what follows %',diff(R,N,lambda t,v:100*(t.net-v)/t.V))
fs=[(t,t.m[np.flatnonzero(t.full)[0]]) for t in S if t.full.any() and t.mt[np.flatnonzero(t.full)[0]]<=5]; print('first full-size reading: won, red less not red',diff([z for z in fs if z[1]<0],[z for z in fs if z[1]>=0],lambda t,v:100.*(t.net>0)))
ft=[(t,t.m[0]) for t in S]; print('first top-bid reading: won, red less not red',diff([z for z in ft if z[1]<0],[z for z in ft if z[1]>=0],lambda t,v:100.*(t.net>0)))
# exclusions one by one
c=[(t.day,t.r['time_in'],t.net-v) for t,v in R]; tot=sum(z[2] for z in c); print('drop one trade',sorted((round(tot-z[2]),z[0],z[1]) for z in c)[:3]); dd={}
for d,_,v in c: dd[d]=dd.get(d,0)+v
print('drop one day',sorted((round(tot-v),d) for d,v in dd.items())[:3])
# decomposition of the first reading, screened
fr=[t for t in S if t.m[0]<0]
ch=[100*(t.fb+fee(t.bid[t.k[0]]*t.q,t.q,False,t.day))/t.V for t in fr]; hs=[100*(t.ask[t.k[0]]-t.bid[t.k[0]])/2/t.paid for t in fr]; mv=[100*((t.ask[t.k[0]]+t.bid[t.k[0]])/2/t.paid-1) for t in fr]
print('red firsts: charges',round(np.median(ch),3),'half spread',round(np.median(hs),3),'mid less paid',round(np.median(mv),3),'n',len(fr)); q=[t for t in P if abs(t.near)<=1]; f2=[100*t.m[0]/t.V for t in q if t.m[0]<0]; print('pair',len(q),'red first',len(f2),'median',round(np.median(f2),2),'under 1 %',sum(x>-1 for x in f2))
# pair record
ok=[t for t in P if abs(t.near)<=1]; print('left out',len(P)-len(ok))
for h in (30,60,120):
    v=[(t,mark(t,h,False)) for t in ok]; v=[(t,x) for t,x in v if x is not None]; r=[z for z in v if z[1]<0]; n=[z for z in v if z[1]>=0]
    print(h,'red lost/won',sum(t.net<=0 for t,_ in r),sum(t.net>0 for t,_ in r),'range',days([(t.day,100.*(t.net>0)) for t,_ in r])[1].round(),'avg %',round(np.mean([100*t.net/t.V for t,_ in r]),2),'| not red',sum(t.net<=0 for t,_ in n),sum(t.net>0 for t,_ in n),'| diff won',diff(r,n,lambda t,v:100.*(t.net>0)))
