import numpy as np
PAIR=["apex_edge","spot_orb45"]
def kind(f): return "x" if f["expiry"] else "e" if f["eve"] else "n"
def fam(b):
    if "c20_" in b: return "c20"
    for p in ("t28","lvl","edge","apex","spot_orb","spot_pb","spot_dc","spot_dual","spot_ft","m1","m2","gap","fade","s01","n01","n02","n06","p0","thr"):
        if b.startswith(p): return {"edge":"apex","t28":"lvl","m1":"m2"}.get(p,p)
    return b
def days(past, rows=None):
    """book -> list of day sums on days it traded, oldest first"""
    o={}
    for d,f,S in past:
        for b,r in S.items(): o.setdefault(b,[]).append(sum(r))
    return o
def trades(past):
    o={}
    for d,f,S in past:
        for b,r in S.items(): o.setdefault(b,[]).extend(r)
    return o
def pool(past, need=.5, quiet=8):
    """books that traded on at least `need` of the sessions and not more than `quiet` trades a day"""
    D=days(past); T=trades(past); n=len(past)
    return [b for b in D if len(D[b])>=max(3,need*n) and len(T[b])/len(D[b])<=quiet]
def top(sc,k,fams=True,floor=0):
    out=[];F=set()
    for b in sorted(sc,key=lambda b:(-sc[b],b)):
        if floor is not None and sc[b]<=floor: break
        if fams and fam(b) in F: continue
        out.append(b);F.add(fam(b))
        if len(out)==k: break
    return out
class Panel:
    """pick(past,facts) -> ordered seats, or {book: exit}. take(s,k,x,seats) may refuse. Until `warm` sessions exist: the pair."""
    def __init__(z,pick,warm=6,exit="own",take=None,maxn=99,stop=None):
        z.pick,z.warm,z.exit,z.take,z.maxn,z.stop=pick,warm,exit,take,maxn,stop; z.day=None
    def __call__(z,s):
        if z.day!=s.day:
            z.day=s.day; z.warming=len(s.past)<z.warm
            q=PAIR if z.warming else z.pick(s.past,s.facts)
            z.seats=list(q); z.ex=q if isinstance(q,dict) else {}
        if len(s.mine)>=z.maxn: return None
        if z.stop and not z.warming and z.stop(s,z): return None
        for b in z.seats:
            for k,x in enumerate(s.sigs):
                if x.book==b and (z.take is None or z.warming or z.take(s,x,z)): return k,z.ex.get(b,z.exit)
