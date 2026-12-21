import json, os, time, sys, random, lib as B
R = B.R; t0 = time.time(); out = []
def go(group, name, rule, how, **kw):
    o, _, _ = B.row(name, rule, how); o["group"] = group; o.update(kw); out.append(o); return o
for L in range(30, 100, 2):
    go("leader_fine", f"only Leader {L}", B.timed(lambda d, f, L=L: L if f == "Leader" else 0, True), f"only Leader rests {L} min, side that lost", minutes=L)
for ss in (True, False):
    s = "side" if ss else "either"
    for mode in ("abs", "with", "against"):
        for P in (10, 15, 20, 25, 30, 40, 50, 60, 80, 100, 150):
            go("move", f"move {mode} {P} {s}", B.moved(P, ss, mode), f"rest until index moved {P} pts ({mode}) from the loss", points=P, mode=mode, same_side=ss)
    for mode in ("abs", "with", "against"):
        for P in (15, 25, 40, 60, 100):
            for cap in (30, 60, 90):
                go("move_cap", f"move {mode} {P} cap{cap} {s}", B.moved(P, ss, mode, cap_min=cap), f"rest ends when index moved {P} pts ({mode}) or after {cap} min", points=P, mode=mode, cap=cap, same_side=ss)
    for P in (15, 25, 40, 60):
        for fl in (15, 30):
            go("move_floor", f"move abs {P} floor{fl} cap60 {s}", B.moved(P, ss, "abs", cap_min=60, floor_min=fl), f"rest at least {fl} min, then until index moved {P} pts or 60 min", points=P, floor=fl, same_side=ss)
    for n in (1, 2, 3, 4, 5, 6, 8):
        for cs in (True, False):
            go("skip", f"skip {n} {'sameside-sig' if cs else 'any-sig'} {s}", B.skipped(n, ss, cs), f"rest until the book gave {n} paper signals since the loss", n=n, count_same_side=cs, same_side=ss)
json.dump(out, open(os.path.join(B.HERE, "s4_other.json"), "w"), indent=1)
print(len(out), "rows", round(time.time() - t0), "s")
