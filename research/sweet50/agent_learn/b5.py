from b4 import *
class Combo:
    parts=(); need=1.          # share of voters that must agree
    def __init__(p): p.P=[c() for c in p.parts]
    def __call__(p,s):
        A=[q(s) for q in p.P]; a=pick(s,PAIR)
        if a is None: return None
        y=[x for x in A if x is not None]
        return a if len(y)>=p.need*len(A)-1e-9 else None
class C_PeakBad(Combo): parts=(PeakStop,BadCrowd)
class C_PeakElo(Combo): parts=(PeakStop,Elo)
class C_PeakLoss(Combo): parts=(PeakStop,BigLoss)
class C_Comm(Combo): parts=(BadCrowd,Elo,GoodLive,BigLoss,Boost,SimilarDays,Markov); need=.55
class C_Comm3(Combo): parts=(BadCrowd,Elo,BigLoss); need=.6
class C_PeakComm:
    def __init__(p): p.a=PeakStop(); p.b=C_Comm()
    def __call__(p,s): x=p.a(s); y=p.b(s); return x if x and y else None
class C_PeakExit:
    def __init__(p): p.a=PeakStop(); p.b=ExitBandit()
    def __call__(p,s): x=p.a(s); y=p.b(s); return y if x else None
class C_Trust(Pol):
    """learn which advisers deserve trust: each adviser's refusals and approvals of past pair trades are scored; refuse when the trust-weighted vote is negative"""
    parts=(BadCrowd,Elo,GoodLive,BigLoss,Boost,SimilarDays,Markov,SideHedge)
    def init(p): p.P=[c() for c in p.parts]; p.w=np.ones(len(p.P)); p.log=[]
    def day(p,s):
        if p.log and p.B.H:
            d=p.B.H[-1]; R={(b,i):r for b,i,r in zip(d.book.tolist(),d.i.tolist(),d.r.tolist())}
            for k,v in p.log:
                if k in R: p.w*=np.exp(.15*np.clip(R[k],-12,20)/12*v)
        p.log=[]
    def go(p,s):
        v=np.array([1. if q(s) is not None else -1. for q in p.P]); a=pick(s,PAIR)
        if a is None: return None
        p.log.append(((s.sigs[a[0]].book,s.t),v)); return a if (p.w@v)/p.w.sum()>=0 else None
def V(c,n,**k): t=type(n,(c,),{}); [setattr(t,a,b) for a,b in k.items()]; return t
M=[C_PeakBad,C_PeakElo,C_PeakLoss,C_Comm,C_Comm3,C_PeakComm,C_PeakExit,C_Trust]
MECHS=[dict(name=c.__name__,how="",make=c) for c in M]
