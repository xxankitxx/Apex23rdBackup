"""Shared pricing. Arrays: bid,ask [time, strike, 0=CE 1=PE]; spot [time]; K sorted strikes (step 50)."""
import numpy as np
LOT=65; FREEZE=1800
SET=[('0','own')]+[('A',x) for x in (100,200,300)]+[('B',x) for x in (100,200,300)]+[('C',x) for x in (100,150,200)]+[('D',x) for x in (100,200,300)]
HOLD=[('E',x) for x in (60,120,'15:00')]+[('F',x) for x in (60,120,'15:00')]+[('G',x) for x in (60,120,'15:00')]+[('H',x) for x in (60,120,'15:00')]
BASE={'E':('0','own'),'F':('C',100),'G':('D',200),'H':('A',200)}
def legs(i,x,s,K,atm):
    """list of (sign, strike, type) ; s=+1 call signal"""
    r=np.where(s>0,0,1); o=1-r
    if i=='0': return [(1,K,r)]
    if i=='A': return [(1,K-s*x,r)]
    if i=='B': return [(1,K,r),(-1,K+s*x,r)]
    if i=='C': return [(1,K-s*x,r),(-1,K+s*x,r)]
    if i=='D': return [(-1,atm,o),(1,atm-s*x,o)]
def price(P,i,x,ti,to,s,K,exp):
    """returns gross per share, money needed, kind money, buy value, sell value (both ways, per share), n legs. nan when a leg has no price"""
    B,A,S,Ks=P; atm=np.round(S[ti]/50)*50; L=legs(i,x,s,K,atm); g=0; dr=0; bv=0; sv=0
    def q(X,t,k,r):
        j=np.round((k-Ks[0])/50).astype(int); ok=(j>=0)&(j<len(Ks)); v=X[t,np.clip(j,0,len(Ks)-1),r]; return np.where(ok&(v>0),v,np.nan)
    for sg,k,r in L:
        if sg>0: a,b=q(A,ti,k,r),q(B,to,k,r); g=g+b-a; dr=dr+a; bv=bv+a; sv=sv+b
        else: a,b=q(B,ti,k,r),q(A,to,k,r); g=g+a-b; dr=dr-a; sv=sv+a; bv=bv+b
    if len(L)==1: m=kind=dr
    else:
        W=x if i in 'D' else 0; kind=dr+W; m=np.maximum(kind,1)+S[ti]*(.04 if exp else .02); kind=np.maximum(kind,1)
    return g,m,kind,bv,sv,len(L)
def fee(q,bv,sv,n):
    return 1.18*(20*2*n*np.ceil(q/FREEZE)+q*(bv+sv)*.0003563)+q*(bv*.00003+sv*.0015)
def chain(ti,to,x,unit,last):
    """fewer, longer: x minutes or '15:00'. returns kept indices and new out times. unit = seconds per step from 09:15"""
    keep=[];out=[];free=-1
    for n,t in enumerate(ti):
        if t<free: continue
        if x=='15:00':
            e=20700//unit
            if t>19800//unit: continue
        else:
            e=min(t+x*60//unit,21900//unit)
            if t>21300//unit: continue
        keep.append(n);out.append(e);free=e
    return np.array(keep,int),np.array(out,int)
