from lab import *
def P0(books,cond=lambda f:True,ex="own",n=99,stop=1e9,dn=-1e9):
    def mk():
        def p(s):
            if len(s.mine)>=n or s.pnl>=stop or s.pnl<=dn: return
            for b in books:
                for k,x in enumerate(s.sigs):
                    if x.book==b and cond(x.f): return k,ex
        return p
    return mk
g=lambda k,lo,hi:(lambda f:f.get(k) is None or lo<=f[k]<=hi)
A,O,L,E,Q,T,B="apex_edge","spot_orb45","c20_9s","edge_bracket_only","sq_expand","t28_st20","spot_pb45"
pools={"pair":[A,O],"L":[L],"E":[E],"A":[A],"T":[T],"Q":[Q],"B":[B],"pair+L":[A,O,L],"pair+E":[A,O,E],"pair+L+Q":[A,O,L,Q],"A+E+L+T":[A,O,E,L,T,Q],"L+pair":[L,A,O],"pair+B":[A,O,B]}
it=[(k+" "+e,P0(v,ex=e)) for k,v in pools.items() for e in ("own","sell +10","sell +10, stop -10")]
conds={"vwap":lambda f:bool(f["vwap_side_with"]),"noRE":lambda f:f["regime"] not in("RANGE","EXHAUSTION"),"rng<1.4":g("range_vs_norm",0,1.4),"er<.12":g("er60",0,.12),"rv>9":g("rv15_spot",9,99),"damp":lambda f:f["gex_regime"]!="MIXED"}
it+=[(k+" / "+c,P0(pools[k],q)) for k in ("pair","pair+L","pair+E","A+E+L+T","T","L","E") for c,q in conds.items()]
ev(it)
