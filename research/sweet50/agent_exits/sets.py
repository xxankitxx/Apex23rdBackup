from fast import *
def fx(books,e):
    def mk():
        def p(s):
            for b in books:
                for k,x in enumerate(s.sigs):
                    if x.book==b: return k,e
        return p
    return mk
a=("apex_edge","spot_orb45")
for bs in [a,a+("c20_9y",),a+("c20_9s",),a+("c20_9v",),a+("ch_break",),a+("sq_expand",),a+("m2.0_s0.6",),a+("noise_brk",),a+("spot_pb45",),("c20_9y",),("c20_9s",),("c20_9y",)+a,a+("edge_gate_trail",)]:
    for e in ('own','stop -10','sell +10, stop -10','sell +15, stop -10','after +10 keep +3'): show("+".join(bs)+" "+e,fx(bs,e),bs)
