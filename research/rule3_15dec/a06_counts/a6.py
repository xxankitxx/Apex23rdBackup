"""a06 COUNTS AND ESCALATION: rule 3 by loss count. Read-only study; writes only into this folder.
spec (a dict):
  scope   'fam' | 'book' | 'acct'    whose losses are counted against the candidate
  side    True = only losses on the candidate's side count
  mode    'total' = losses today ; 'row' = losses in a row (a win clears the count)
  clear   'group' | 'fam' | 'acct'    (mode row) whose win clears: same group / the family either side / any account win
  sched   minutes of rest after the 1st, 2nd, 3rd... loss (last value repeats); 0 = no rest; 9999 = rest of the day
  x2      None or (n, minutes, side): after n ACCOUNT losses in a row (any book), nothing for `minutes`
          side: 'any' = blocks everything ; 'same' = blocks only the side of the last loss ; 'sameside_run' = the n losses must be on one side, blocks that side
  x2_from 'last' rest counted from the last loss
"""
import json, os, sys
os.environ.setdefault("APEX_PORT", "8986")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import r3kit as R
EOD = 9999
OUT = os.path.join(HERE, "results.jsonl")


def lost(x):
    return (x.get("pnl_rs") or 0) <= 0


def make(spec):
    scope = spec.get("scope", "fam"); side = spec.get("side", True); mode = spec.get("mode", "total"); clear = spec.get("clear", "group")
    sched = tuple(spec.get("sched") or ()); x2 = spec.get("x2"); fams = spec.get("fams"); paper = spec.get("paper")

    def rule(day, trig, m, t, closed, ctx):
        if not closed:
            return None
        if sched and paper:
            # count the candidate book's own PAPER trades finished by now (taken by the account or not); never anything after trig
            n = 0; last = None
            for x in sorted(ctx["all"].get(m["book"], []), key=lambda x: float(x["t_out"])):
                if float(x["t_out"]) > trig or float(x["t_in"]) >= float(t["t_in"]):
                    continue
                grp = (not side or x["rr"] == t["rr"])
                if float(x["exit"]) <= float(x["entry"]):
                    if grp:
                        n += 1; last = float(x["t_out"])
                elif mode == "row" and grp:
                    n = 0; last = None
            if n:
                mins = sched[min(n, len(sched)) - 1]
                if mins and trig < last + 60.0 * mins:
                    return f"paper count rest: loss {n}, {mins} min"
        elif sched and (not fams or R.fam(m["book"]) in fams):
            f = R.fam(m["book"]); n = 0; last = None
            for x in closed:
                samef = (scope == "acct") or (R.fam(x["src"]) == f if scope == "fam" else x["src"] == m["book"])
                grp = samef and (not side or x["rr"] == t["rr"])
                if lost(x):
                    if grp:
                        n += 1; last = float(x["t_out"])
                elif mode == "row" and (grp if clear == "group" else samef if clear == "fam" else True):
                    n = 0; last = None
            if n:
                mins = sched[min(n, len(sched)) - 1]
                if mins and trig < last + 60.0 * mins:
                    return f"count rest: loss {n}, {mins} min"
        if x2:
            k, mins, how = x2
            if len(closed) >= k and all(lost(x) for x in closed[-k:]) and trig < float(closed[-1]["t_out"]) + 60.0 * mins:
                if how == "any":
                    return f"account pause: {k} losses in a row"
                if how == "same" and closed[-1]["rr"] == t["rr"]:
                    return f"account pause (side of last loss): {k} in a row"
                fl = {R.fam(x["src"]) for x in closed[-k:]}
                if how == "diff_fam" and len(fl) > 1:
                    return f"account pause ({k} losses in a row, different families)"
                if how == "one_fam" and len(fl) == 1:
                    return f"account pause ({k} losses in a row, one family)"
                if how == "losers_only" and R.fam(m["book"]) in fl:
                    return f"account pause for the families that lost ({k} in a row)"
                if how == "others_only" and R.fam(m["book"]) not in fl:
                    return f"account pause for the families that did not lose ({k} in a row)"
                if how == "sameside_run" and all(x["rr"] == t["rr"] for x in closed[-k:]):
                    return f"account pause ({k} losses in a row on this side)"
        fp = spec.get("fp")
        if fp:
            # family pause: the LAST k account trades all lost and all came from one family (optionally one side too)
            k, mins, block = fp["k"], fp["mins"], fp.get("block", "all"); last = closed[-k:]
            if len(closed) >= k and all(lost(x) for x in last) and trig < float(last[-1]["t_out"]) + 60.0 * mins:
                f0 = R.fam(last[-1]["src"]); s0 = last[-1]["rr"]
                if all(R.fam(x["src"]) == f0 for x in last) and (not fp.get("same_side") or all(x["rr"] == s0 for x in last)) \
                        and (not fp.get("fams") or f0 in fp["fams"]):
                    mine = R.fam(m["book"]) == f0
                    if block == "all" or (block == "fam" and mine) or (block == "others" and not mine) or (block == "side" and t["rr"] == s0) \
                            or (block == "fam_side" and mine and t["rr"] == s0) or (block == "other_side" and t["rr"] != s0):
                        return f"family pause: {k} losses in a row by {f0}, {mins} min, blocks {block}"
        return None
    return rule


def score(name, spec, by, ref):
    sc = R.K.evaluate(by)
    g = lambda k: {"end": round(sc[k]["end_rs"]), "trades": sc[k]["trades"], "lost": sc[k]["lost"], "fall": sc[k]["deepest_fall_pct"]}
    return {"name": name, "spec": spec, "all36": g("all36"), "live10": g("live10"), "first18": g("first18"), "last18": g("last18"),
            "no_big": g("no_big_days"), "costs": g("real_costs"), "better": sc["days_better_than_four"], "worse": sc["days_worse_than_four"],
            "ref_losers": sum(r["ret_pct"] <= 0 for r in ref), "ref_winners": sum(r["ret_pct"] > 0 for r in ref),
            "ref_big": sum(r["ret_pct"] >= 20 for r in ref), "ref_best": max([r["ret_pct"] for r in ref], default=None)}


def done():
    d = {}
    if os.path.exists(OUT):
        for ln in open(OUT, encoding="utf-8"):
            if ln.strip():
                r = json.loads(ln); d[r["name"]] = r
    return d


def batch(specs, limit=100.0):
    """specs: [(name, spec)]. Runs those not yet in results.jsonl, stops before `limit` seconds. Returns how many are left."""
    import time
    t0 = time.time(); have = done(); left = 0
    with open(OUT, "a", encoding="utf-8") as fh:
        for name, spec in specs:
            if name in have:
                continue
            if time.time() - t0 > limit:
                left += 1; continue
            by, ref = R.run(make(spec)) if spec is not None else R.run(None)
            fh.write(json.dumps(score(name, spec, by, ref)) + "\n"); fh.flush()
    return left


def cr(x):
    return f"{x/1e7:9.2f}cr" if abs(x) >= 1e7 else f"{x/1e5:9.2f}L "


def show(r):
    a = r["all36"]
    return (f"{r['name'][:46]:46s} {a['lost']:3d}/{a['trades']:3d} {cr(a['end'])} fall {a['fall']:6.1f} | live {cr(r['live10']['end'])} {r['live10']['lost']:2d}/{r['live10']['trades']:2d}"
            f" | f18 {cr(r['first18']['end'])} l18 {cr(r['last18']['end'])} | nobig {cr(r['no_big']['end'])} | costs {cr(r['costs']['end'])} | +{r['better']:2d} -{r['worse']:2d} | ref L{r['ref_losers']} W{r['ref_winners']} big{r['ref_big']}")
