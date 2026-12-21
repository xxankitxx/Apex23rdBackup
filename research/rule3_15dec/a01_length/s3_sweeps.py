import json, os, time, sys, lib as B
R = B.R; t0 = time.time(); out = []; quiet = "-q" in sys.argv
def go(group, name, rule, how, **kw):
    o, _, _ = B.row(name, rule, how); o["group"] = group; o.update(kw); out.append(o)
    if not quiet: print(B.show(o))
    return o
def lab(L): return "day" if L == B.INF else str(L)
print("# fine steps round 60, side that lost")
for L in list(range(46, 80)):
    go("fine", f"side {L}", B.timed(L, True), f"{L} min, side that lost", minutes=L)
print("# only one family rests")
for ss in (True, False):
    for F in B.FAMS:
        for L in (15, 30, 45, 60, 75, 90, 120, B.INF):
            go("one_family", f"only {F} {lab(L)} {'side' if ss else 'either'}", B.timed(lambda d, f, F=F, L=L: L if f == F else 0, ss),
               f"only {F} rests {lab(L)} min", family=F, minutes=lab(L), same_side=ss)
print("# all rest 60 (side), one family differs")
for F in B.FAMS:
    for L in (0, 15, 30, 45, 75, 90, 120, B.INF):
        go("one_differs", f"60 but {F} {lab(L)}", B.timed(lambda d, f, F=F, L=L: L if f == F else 60, True), f"side that lost; 60 min, {F} {lab(L)}", family=F, minutes=lab(L))
print("# per-family mix, side that lost (Opening range never has a same-side case, left at 60)")
for LL in (0, 30, 45, 60, 75):
    for LB in (0, 5, 15, 30, 60):
        for LP in (0, 60, 120):
            mp = {"Leader": LL, "Breakout": LB, "Pullback": LP, "Opening range": 60}
            go("mix", f"Ld{LL} Bk{LB} Pb{LP}", B.timed(lambda d, f, mp=mp: mp[f], True), f"side that lost; minutes by family {mp}", mp=mp)
print("# expiry days vs other days")
for ss in (True, False):
    G = (0, 15, 30, 45, 60, 75, 90, 120) if ss else (0, 15, 30, 60, 90)
    for LE in G:
        for LO in G:
            go("expiry", f"{'side' if ss else 'either'} exp{LE} oth{LO}", B.timed(lambda d, f, LE=LE, LO=LO: LE if d in R.EXPIRY else LO, ss),
               f"{LE} min on expiry days, {LO} on other days", exp=LE, oth=LO, same_side=ss)
json.dump(out, open(os.path.join(B.HERE, "s3_sweeps.json"), "w"), indent=1)
print(len(out), "rows", round(time.time() - t0), "s")
