from b7 import *
def G(q):
    class X(GuestGate):
        def init(p): GuestGate.init(p); p.m.q=q
    X.__name__="GG%s"%q; return X
class PL2(C_PeakLoss): parts=(PeakStop,V(BigLoss,"a",q=.2))
class PL4(C_PeakLoss): parts=(PeakStop,V(BigLoss,"b",q=.4))
class PE12(C_PeakElo): parts=(PeakStop,V(Elo,"c",top=12))
class PE40(C_PeakElo): parts=(PeakStop,V(Elo,"d",top=40))
class PB4(C_PeakBad): parts=(PeakStop,V(BadCrowd,"e",mg=4))
M=[G(.5),G(.8),PL2,PL4,PE12,PE40,PB4,OpenLogit]
MECHS=[dict(name=c.__name__,how="",make=c) for c in M]
