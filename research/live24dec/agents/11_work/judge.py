"""Judge B and A5 from ex_*.jsonl. Net = stored cost line fitted on the book's own trades."""
import json,glob,numpy as np
rng=np.random.default_rng(4); X=[json.loads(l) for f in sorted(glob.glob('ex_*.jsonl')) for l in open(f)]
B=[r for r in X if r['kind']=='book']; C=[r for r in X if r['kind']=='any']
c1,c0=np.polyfit([r['stored'] for r in B],[r['net'] for r in B],1); N=lambda v:c0+c1*v
print('days',len({r['day'] for r in X}),'book',len(B),'control',len(C),'net = %.3f + %.4f x rule'%(c0,c1),'replay equals stored on',sum(abs(r['stored']-r['R']['base'][0])<.05 for r in B))
D=sorted({r['day'] for r in X}); ix={d:i for i,d in enumerate(D)}; I=rng.integers(0,len(D),(4000,len(D))); half=[r['day'] for r in B][len(B)//2]; print('halves split at',half)
def dm(rows,val):
    s=np.zeros(len(D));c=np.zeros(len(D))
    for r in rows: s[ix[r['day']]]+=val(r); c[ix[r['day']]]+=1
    return s.sum()/max(c.sum(),1),s[I].sum(1)/np.maximum(c[I].sum(1),1)
rg=lambda b,a=1.25:'(%+.2f to %+.2f)'%tuple(np.percentile(b,[a/2,100-a/2]))
print('\nB: ranges are 98.75 %')
for g,rows in(('BOOK',B),('CONTROL',C)):
    b=np.array([N(r['R']['base'][0]) for r in rows]); print(g,'as is: lost',(b<=0).sum(),'of',len(b),'mean %+.2f'%b.mean(),'median minutes held',np.median([r['R']['base'][1] for r in rows])/60)
for q in('E1','E2','E3','E4'):
    f=lambda r:c1*(r['R'][q][0]-r['R']['base'][0]); m,bb=dm(B,f); mc,bc=dm(C,f)
    b=np.array([N(r['R']['base'][0]) for r in B]); a=np.array([N(r['R'][q][0]) for r in B]); h=[np.mean([f(r) for r in B if (r['day']<half)==w]) for w in(True,False)]
    ch=np.array([f(r) for r in B]); far=np.array([r['g']>=.5 for r in B])
    print(q,'mean %+.2f -> %+.2f'%(b.mean(),a.mean()),'change %+.2f'%m,rg(bb),'halves %+.2f %+.2f'%tuple(h),'| control %+.2f'%mc,rg(bc),'| book less control %+.2f'%(m-mc),rg(bb-bc),'| changed',(abs(ch)>.01).sum(),'lost',(b<=0).sum(),'->',(a<=0).sum(),'losers turned',((b<=0)&(a>0)).sum(),'winners lost',((b>0)&(a<=0)).sum(),'| gained on losers %+.0f, given up on winners %+.0f'%(ch[b<=0].sum(),ch[b>0].sum()))
print('\nA5: buys at every 20th minute outside the range, by distance from the open')
F=lambda r:N(r['R']['base'][0])
def gap(rows,x=.5,n=''):
    a=[r for r in rows if r['g']>=x];b=[r for r in rows if r['g']<x]
    if len(a)<5 or len(b)<5: print(n,'too few',len(a),len(b));return
    ma,ba=dm(a,F);mb,bb=dm(b,F); print(n,'far %d, %d lost, %+.2f | near %d, %d lost, %+.2f | gap %+.2f'%(len(a),sum(F(r)<=0 for r in a),ma,len(b),sum(F(r)<=0 for r in b),mb,ma-mb),rg(ba-bb,5)); return ba-bb
g1=gap(C,n='control');g2=gap(B,n='book'); print('book gap less control gap',rg(g2-g1,5))
for t0,t1 in((0,4500),(4500,9900),(9900,99999)): gap([r for r in C if t0<=r['i']<t1],n='control, clock %d-%d min'%(t0//60,t1//60))
for e in(True,False): gap([r for r in C if r['exp']==e],n='control expiry '+str(e))
