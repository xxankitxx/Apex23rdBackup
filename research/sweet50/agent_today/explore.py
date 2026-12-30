import sys; sys.path.insert(0,'research/sweet50')
import bench, numpy as np
P=bench.load()
feat=[]
for d in P['days']:
    D=P['data'][d]; fin=D['fin']
    print(d,D['facts'],len(D['rows']),'win%%%.0f avg%.1f'%(100*np.mean([x.r>0 for x in fin]),np.mean([x.r for x in fin])),
      'pair',[(x.book[:4],x.i//60,round(x.r)) for x in sorted(fin,key=lambda x:x.i) if x.book in('apex_edge','spot_orb45')])
    for r in D['rows']:
        t=r[0]; al=[x for x in fin if x.o<=t]; rs=[x.r for x in al if x.book==r[1]]
        sd=[x.r for x in al if x.rr==r[2]]; op=[x.r for x in al if x.rr!=r[2]]; rec=[x.r for x in al if x.o>t-1800]
        g=lambda z:np.mean(np.array(z)>0) if len(z)>4 else -1
        feat.append((d,t//60,r[1],r[2],len(rs),np.mean(np.array(rs)>0) if rs else -1,sum(rs),rs[-1] if rs else 0,rs[-2] if len(rs)>1 else 0,g(sd),g(op),g(rec),float(r[3][0])))
F=feat; R=np.array([f[-1] for f in F]);half=np.array([f[0]>=P['days'][15] for f in F])
def rep(n,m):
    m=np.array(m)
    if m.sum()<20: return
    dd=len({F[i][0] for i in np.where(m)[0]})
    print(f"{n:34} n{m.sum():5} days{dd:3} win{100*(R[m]>0).mean():4.0f} avg{R[m].mean():6.2f} | halves {R[m&~half].mean():6.2f} {R[m&half].mean():6.2f}")
C=lambda i:np.array([f[i] for f in F])
n,w,s,l1,l2,sd,op,rc,mn=[C(i) for i in (4,5,6,7,8,9,10,11,1)]
rep('all',n>=0)
for a,b in((0,45),(45,90),(90,150),(150,240),(240,300),(300,380)): rep(f'min {a}-{b}',(mn>=a)&(mn<b))
for k in range(0,8): rep(f'trade no {k+1}',n==k)
for a in(0,.25,.5,.75,1): rep(f'n>=2 win in[{a},{a+.25})',(n>=2)&(w>=a)&(w<a+.25))
for a in(0,.5,.75,1): rep(f'n>=4 win>={a}',(n>=4)&(w>=a))
rep('last won',(n>0)&(l1>0));rep('last lost',(n>0)&(l1<=0));rep('2 won',(l2>0)&(l1>0));rep('2 lost',(l2<0)&(l1<0));rep('LW',(l2<0)&(l1>0));rep('WL',(l2>0)&(l1<0))
for a,b in((-300,-30),(-30,0),(0,20),(20,50),(50,80),(80,900)): rep(f'day sum {a}..{b}',(n>0)&(s>=a)&(s<b))
for nm,z in(('same side win',sd),('opp side win',op),('recent 30m win',rc)):
    for a in(0,.2,.35,.5,.65,.8): rep(f'{nm} [{a},+.15)',(z>=a)&(z<a+.15))
