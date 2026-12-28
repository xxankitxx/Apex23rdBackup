"""Of the 80 account trades red at one minute: does it help to ask whether the option STAYED under its support for 60 seconds or came back sooner?
The document says its 35 broken cases show that the next design must make that difference. It did not test it. Here it is, on the same 35."""
from core import *
A={x['key']:x for x in pickle.load(open(W+'a1.pkl','rb'))}; R={key(r):r for r in cohorts()['Account']}
N=[k for k,x in A.items() if x['good'] and x['n60'] is not None and x['n60']<0]; B=[k for k in N if A[k]['S'] and A[k]['sc'] is not None and 0<A[k]['sc']<=A[k]['t60']]
print('red',len(N),'broken',len(B)); G={'back within 60 s':[],'stayed under 60 s':[],'sold before 60 s were over':[]}; still=0
for k in B:
    r=R[k]; sec,b,a,q=inside(r); e=[z for z in breaks(sec,b,a,A[k]['S'])]; st,bk,end=e[0]; g='back within 60 s' if bk is not None and bk-st<60 else 'stayed under 60 s' if (bk or end)-st>=60 else 'sold before 60 s were over'; G[g].append(k)
    u=[z for z in e if z[0]<=A[k]['t60'] and (z[1] is None or z[1]>A[k]['t60'])]; still+=bool(u)
for g,K in G.items():
    v=[A[k]['net']-A[k]['n60'] for k in K]; print(g,len(K),'won',sum(A[k]['net']>0 for k in K),'mark to sale',round(sum(v)),'middle',round(float(np.median(v))) if v else None,'days',len({k[0] for k in K}),sorted(round(z) for z in v)[-3:])
print('still under the support at the minute mark',still,'of',len(B))
D=sorted({k[0] for k in B}); ix={d:i for i,d in enumerate(D)}; I=np.random.default_rng(20).integers(0,len(D),(10000,len(D)))
def s(K,f):
    v=np.zeros(len(D))
    for k in K: v[ix[k[0]]]+=f(A[k])
    return v[I].sum(1)
a,b=G['back within 60 s'],G['stayed under 60 s']
with np.errstate(all='ignore'): z=100*(s(a,lambda x:x['net']>0)/s(a,lambda x:1)-s(b,lambda x:x['net']>0)/s(b,lambda x:1)); print('share of winners, back minus stayed: points',np.round(np.nanpercentile(z,[2.5,50,97.5])))
