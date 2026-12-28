"""Agent 17: (1) random entries today after the restart: ATM call and put each 5 min 12:55-14:40, +20/-10/30 min, last prices, no cost and 0.51 %.
(2) the single nearest miss: had the 60-point bar been lower, the 57-point rise of 13:24. (3) the same put at the 14:00-14:20 high."""
import numpy as np
Z=np.load('sec.npz'); T=lambda h,m,s=0:(h*3600+m*60+s)-33300
def ff(a):
    a=a.copy(); l=np.nan
    for i in range(len(a)):
        if a[i]==a[i]: l=a[i]
        else: a[i]=l
    return a
S=ff(Z['NIFTY_SPOT']); O={}
def opt(k,r):
    n=f'NIFTY_OPT_2026-12-29_{k}_{r}'
    if n not in O: O[n]=ff(Z[n])
    return O[n]
def play(i,k,r,hold=1800):
    p=opt(k,r); e=p[i+1]
    for j in range(i+2,min(i+1+hold,T(15,0))+1):
        x=100*(p[j]/e-1)
        if x>=20 or x<=-10: break
    return e,p[j],x,j
h=lambda i:'%02d:%02d:%02d'%((i+33300)//3600,(i+33300)//60%60,(i+33300)%60)
R=[]
for i in range(T(12,55),T(14,41),300):
    k=int(round(S[i]/50)*50)
    for r in('CE','PE'): R.append((h(i),r,play(i,k,r)[2]))
for r in ('CE','PE'):
    v=np.array([x[2] for x in R if x[1]==r]); print(r,len(v),'lost after cost',(v-.51<0).sum(),'mean %+.2f net %+.2f'%(v.mean(),v.mean()-.51))
v=np.array([x[2] for x in R]); print('all',len(v),'lost',(v-.51<0).sum(),'net %+.2f'%(v.mean()-.51),'best %+.1f worst %+.1f'%(v.max(),v.min()))
a,b=T(12,44),T(13,30,40); w=S[a:b]
hi=np.argmax(w)+a; print('high',S[hi],h(hi)); lo=S[max(0,hi-2700):hi].min(); f=(S[hi]-S[hi:T(13,31)])/(S[hi]-lo); q=hi+np.argmax(f>=.5); print('low',lo,'range',S[hi]-lo,'50 % back at',h(q),S[q])
for k in (25300,25350): e,x,ret,j=play(q,k,'CE'); print('CE',k,e,x,'%+.1f'%ret,h(j))
seg=S[T(13,40,3):T(14,13,23)]; m=np.argmax(seg)+T(13,40,3); print('best bounce',S[m],h(m),'needed',25348.0-0.5*(25348.0-25262.5),'short by',25305.25-S[m])
