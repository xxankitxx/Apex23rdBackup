import json, os, time, sys, random, lib as B
R = B.R; t0 = time.time(); out = []
def go(group, name, rule, how, **kw):
    o, _, _ = B.row(name, rule, how); o["group"] = group; o.update(kw); out.append(o); return o
for ss in (True, False):
    s = "side" if ss else "either"
    for P in (5, 10, 15, 20, 25, 30, 35, 40, 50, 70):
        for cap in (30, 45, 60, 75, 90):
            go("with_cap", f"with {P} cap{cap} {s}", B.moved(P, ss, "with", cap_min=cap), f"rest {cap} min, ends early once the index has moved {P} pts the candidate's way", points=P, cap=cap, same_side=ss)
# Leader-only versions of the early release
def only(fams, rule):
    return lambda day, trig, m, t, closed, ctx: rule(day, trig, m, t, closed, ctx) if B.fam(m["book"]) in fams else None
for P in (15, 25, 40):
    for cap in (60, 75):
        go("with_cap_leader", f"Leader with {P} cap{cap} side", only(("Leader",), B.moved(P, True, "with", cap_min=cap)), "Leader only", points=P, cap=cap)
# placebos
def after_win(minutes, same_side=True):
    def rule(day, trig, m, t, closed, ctx):
        f = B.fam(m["book"])
        for x in reversed(closed):
            if (x.get("pnl_rs") or 0) > 0 and B.fam(x["src"]) == f and (not same_side or x["rr"] == t["rr"]):
                return "placebo" if trig < float(x["t_out"]) + 60.0 * minutes else None
        return None
    return rule
for L in (15, 30, 60, 90):
    for ss in (True, False):
        go("placebo_win", f"PLACEBO after a WIN {L} {'side' if ss else 'either'}", after_win(L, ss), "rest after a winning trade instead", minutes=L, same_side=ss)
def rnd(seed, p):
    memo = {}
    def rule(day, trig, m, t, closed, ctx):
        k = (day, m["book"], t["t_in"])
        if k not in memo:
            memo[k] = random.Random(f"{seed}|{k}").random() < p
        return "placebo" if memo[k] else None
    return rule
for seed in range(150):
    go("placebo_random", f"PLACEBO random {seed}", rnd(seed, 19.0 / 257.0), "refuse a random 7 % of candidates (about 19, like rule 3)", seed=seed)
json.dump(out, open(os.path.join(B.HERE, "s5_more.json"), "w"), indent=1)
print(len(out), "rows", round(time.time() - t0), "s")
