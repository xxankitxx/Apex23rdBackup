"""Shared rule logic. A session object needs: buyable price arrays per contract, exit function, index seconds."""
import numpy as np
W1,W2,W3=120,900,180
def dead_at(sp,a,b,d,stop,tgt):
    """first second in [a,b) when the setup is over (level reached / other edge), or b"""
    x=sp[a:b]; c=(x-stop)*d<=0
    if tgt is not None: c=c|((x-tgt)*d>=0)
    return a+int(np.argmax(c)) if c.any() else b
def limit(A,sp,tr,L,through,d,stop,tgt,end):
    """second when A <= L*through first happens within W1"""
    b=min(tr+1+W1,end); b=dead_at(sp,tr+1,b,d,stop,tgt); c=A[tr+1:b]<=L*through
    return tr+1+int(np.argmax(c)) if c.any() else None
def retest(sp,tr,edge,pts,d,stop,tgt,end):
    b=min(tr+1+W2,end); b=dead_at(sp,tr+1,b,d,stop,tgt); c=(sp[tr+1:b]-edge)*d<=-pts
    return tr+1+int(np.argmax(c)) if c.any() else None
def cool(P,tr,X,end):
    """None = buy at once; else the second to buy"""
    p0=P[tr-60]
    if not p0>0 or (P[tr]/p0-1)*100<X: return None
    L=P[tr]-(P[tr]-p0)/3; b=min(tr+W3,end); c=P[tr+1:b]<=L
    return tr+1+int(np.argmax(c)) if c.any() else b
