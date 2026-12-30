from lib import *
A,O,L,V,T="apex_edge","spot_orb45","c20_9y","c20_9v","t28_tt8"
def pan(f,gate=None):
    """f(s)-> ordered [(book,exit)]"""
    def mk():
        def p(s):
            if gate and not gate(s): return None
            for bk,e in f(s):
                for k,x in enumerate(s.sigs):
                    if x.book==bk: return k,e
        return p
    return mk
PR=[(A,"own"),(O,"own")]
own=lambda *a:[(x,"own") for x in a]
I=[]
I.append(("L alone",pan(lambda s:own(L)))); I.append(("A alone",pan(lambda s:own(A))))
I.append(("pair+L",pan(lambda s:own(A,O,L)))); I.append(("pair,L150-285",pan(lambda s:PR+(own(L) if 150<=s.min<285 else []))))
I.append(("shift L only midday",pan(lambda s:own(L) if 150<=s.min<285 else PR)))
I.append(("pair, L15-30+150-285",pan(lambda s:PR+(own(L) if 150<=s.min<285 or 15<=s.min<30 else []))))
I.append(("L first 15-30+150-285 else pair",pan(lambda s:own(L,A,O) if 150<=s.min<285 or 15<=s.min<30 else PR)))
I.append(("L only in 15-30+150-285, else pair",pan(lambda s:own(L) if 150<=s.min<285 or 15<=s.min<30 else PR)))
for q in (60,105,150,240,285): I.append((f"pair until {q}",pan(lambda s:PR,lambda s,q=q:s.min<q)))
for q in (15,45,75): I.append((f"pair from {q}",pan(lambda s:PR,lambda s,q=q:s.min>=q)))
I.append(("no 105-150",pan(lambda s:PR,lambda s:not 105<=s.min<150)))
I.append(("no 15-45",pan(lambda s:PR,lambda s:not 15<=s.min<45)))
for q in (15,30,60): I.append((f"gap after close {q}",pan(lambda s:PR,lambda s,q=q:not s.mine or s.t-s.mine[-1].o>=q*60)))
for q in (1,2,3,4): I.append((f"max {q}",pan(lambda s:PR,lambda s,q=q:len(s.mine)<q)))
I.append(("no expiry",pan(lambda s:PR,lambda s:not s.facts["expiry"])))
I.append(("expiry L, else pair",pan(lambda s:own(L) if s.facts["expiry"] else PR)))
I.append(("eve pull only",pan(lambda s:own(A) if s.facts["eve"] or s.facts["expiry"] else PR)))
I.append(("eve pull only no exp",pan(lambda s:own(A) if s.facts["eve"] else PR,lambda s:not s.facts["expiry"])))
g=lambda s,x:(s.facts["gap"] or 0)
I.append(("gap<75 L, >75 pair",pan(lambda s:own(L) if abs(s.facts["gap"] or 0)<75 else PR)))
I.append(("gap<75 pair+L, >75 pair",pan(lambda s:own(A,O,L) if abs(s.facts["gap"] or 0)<75 else PR)))
for e in ("sell +10","sell +15","sell +20","stop -5","after +10 keep +3","wait for +5, stop -30","wait for +10, stop -30","wait for +5, no stop","wait for +3, no stop","wait for +10, no stop"): I.append(("pair "+e,pan(lambda s,e=e:[(A,e),(O,e)])))
for e in ("wait for +10, no stop","wait for +5, no stop","sell +10"): I.append(("first trade only "+e,pan(lambda s,e=e:[(A,e),(O,e)],lambda s:not s.mine)))
if __name__=="__main__": show(I)
