import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec','D:/ApexOptions/research/books25dec/agents/10_work']
import bench30 as Q
from sim import *
import pickle
L30=set(Q.L30)
def ex(P,R=None,sib='y'):
    """net %, seconds, reason, best bid %, with idea 5 (('Q',N)) or 8 (('T',x))"""
    if P is None: return None
    n0,h0,w0=run(P,sib)
    if R and ((R[0]=='Q' and P['exp']) or (R[0]=='T' and not P['exp'])):
        r=P['r']; g=P['g']; n=P['n']
        c=(n>=R[1])&(n<R[1]+2)&(g<.03)&(r<0) if R[0]=='Q' else r>=R[1]/100
        if c.any():
            j=int(np.argmax(c))
            if j+2<h0: j2=min(j+1,len(P['b'])-1); n0,h0,w0=(P['b'][j2]/P['e']-1)*100-B.FEES,j2+1,'RULE'
    return n0,h0,w0,P['g'][min(h0,len(P['g']))-1]*100
def find(D,s,ce,itm,expiry,want=None):
    """nearest live contract with the same distance in the money"""
    S=D.spot[s]; k0=want if want else S-itm if ce else S+itm; best=None
    for key,k in D.ix.items():
        q=key.split('|')
        if len(q)<5 or q[1]!='OPT' or q[2]!=expiry or q[4]!=('CE' if ce else 'PE'): continue
        d=abs(float(q[3])-k0)
        if D.ask[k,s]>0 and D.bid[k,s]>0 and D.age[k,s]<8 and (best is None or d<best[0]): best=(d,k,float(q[3]))
    return best if best and best[0]<=60 else None
