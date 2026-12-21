import json, os, sys, time
import facts as F
AK = F.AK
HERE = os.path.dirname(os.path.abspath(__file__))
def mk(pred, why="day-so-far rule"):
    def rule(day, trig, m, t, closed, ctx):
        f = F.facts(trig, m["book"], t, closed); f["day"] = day
        return why if pred(f) else None
    return rule
def brief(o):
    a = o["all36"]
    return {"lost": a["lost"], "trades": a["trades"], "lost_change": o["lost_change"], "end_rs": a["end_rs"], "x": o["x"], "x_first18": o["x_first18"], "x_last18": o["x_last18"],
            "x_live": o["x_live"], "x_nobig": o["x_nobig"], "x_costs": o["x_costs"], "fall": a["deepest_fall_pct"], "big_wins": o["big_wins"], "refused_L_W_G": o["extra_refused"],
            "days_better_worse_same": o["days"], "passes": o["passes"], "strict": o["passes_strict"]}
def sweep(rnd, preds, two=True, quiet=False):
    """preds: {name: predicate on facts}. Appends every variant to variants.json; returns {name: brief}."""
    p = os.path.join(HERE, "variants.json"); allv = json.load(open(p)) if os.path.exists(p) else {}
    out = {}
    for nm, pr in preds.items():
        r = mk(pr, nm); by, ref = AK.run(extra=r); o = AK.score(by, ref); b = brief(o); t2 = None
        if o["passes"] and two:
            t2 = AK.two(extra=r); b["dec14_15"] = [t2["lost"], t2["trades"], t2["end_rs"]]
        b["round"] = rnd; out[nm] = b; allv[nm] = b
        if not quiet or o["passes"]: print(AK.line(nm, o, t2), flush=True)
    json.dump(allv, open(p, "w"), indent=1)
    return out
_TB = []
def touched(pred):
    """how many of alpha's own trades the rule would refuse first-hand: [losers, winners under 20, wins of 20+]."""
    if not _TB: _TB.extend(F.table())
    c = [0, 0, 0]
    for r in _TB:
        try: hit = pred(r)
        except TypeError: hit = False
        if hit: c["LWG".index(r["cls"])] += 1
    return c
def sweep2(rnd, preds, lo=0, hi=10**9, need=lambda c: c[0] >= 1):
    """as sweep, but variants that touch none of alpha's trades (or fail `need`) are logged without a run; runs only items lo..hi of the rest."""
    p = os.path.join(HERE, "variants.json"); allv = json.load(open(p)) if os.path.exists(p) else {}
    todo = {}
    for nm, pr in preds.items():
        c = touched(pr)
        if need(c): todo[nm] = pr
        else: allv[nm] = {"round": rnd, "not_run": True, "touches_L_W_G": c, "passes": False}
    json.dump(allv, open(p, "w"), indent=1)
    names = list(todo)[lo:hi]; print(len(preds), "variants,", len(todo), "worth a run, running", len(names), flush=True)
    return sweep(rnd, {n: todo[n] for n in names}, quiet=True)
