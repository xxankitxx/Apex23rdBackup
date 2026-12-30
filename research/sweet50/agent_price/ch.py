import time; from fast import *
def ch(panel,ex,stop=None):
    def m():
        def p(s):
            if stop is not None and s.pnl>=stop: return None
            for b in panel:
                for k,x in enumerate(s.sigs):
                    if x.book==b: return k,ex
        return p
    return m
PA=["apex_edge","spot_orb45"]
Q={'pair':PA,'pair+Ls':PA+['c20_9s'],'Ls':['c20_9s'],'pair+Lv':PA+['c20_9v'],'pair+Ls+pb':PA+['c20_9s','spot_pb45'],'pair+pb':PA+['spot_pb45'],'pair+Ls+sq+m':PA+['c20_9s','sq_expand','m2.0_s0.5'],'wide':PA+['c20_9s','edge_gate_trail','edge_bracket_only','m2.0_s0.5','sq_expand','ch_break','t28_st20','spot_pb45']}
t=time.time()
for q,b in Q.items():
    for e in ['own','sell +10','sell +20','after +10 keep +3','sell +10, stop -10','wait for +5, stop -30','wait for +10, stop -30']:
        for st in (None,5): print(rep(f"{q} {e} {st or ''}",frun(ch(b,e,st),b)))
print(time.time()-t)
