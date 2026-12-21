import json, os, sys, time
import numpy as np
import crowd as CR
AK = CR.AK
HERE = os.path.dirname(os.path.abspath(__file__)); LOG = os.path.join(HERE, "variants.jsonl")
FAMS = {"L": "Leader", "P": "Pullback", "N": "noise_brk", "O": "Opening range", "F": "spot_pb45"}


def cond(k, op, thr, need=None):
    """one reading against a line; need = (count_key, min) asks for at least that many finished trades behind a rate/average."""
    def c(f):
        v = f.get(k)
        if v is None or not np.isfinite(v): return False
        if need and f.get(need[0], 0) < need[1]: return False
        return v >= thr if op == ">=" else v <= thr
    return c


def mk(conds, fams="LPNOF", how=all, tag="crowd"):
    fs = {FAMS[x] for x in fams}; conds = conds if isinstance(conds, (list, tuple)) else [conds]
    def rule(day, trig, m, t, closed, ctx):
        if AK.fam(m["book"]) not in fs: return None
        f = CR.feats(day, trig, t["rr"], ctx["all"])
        return tag if how(c(f) for c in conds) else None
    return rule


def test(name, rule, rnd, two=False, quiet=False, spec=None):
    by, ref = AK.run(extra=rule, spec=spec); o = AK.score(by, ref); t2 = AK.two(extra=rule, spec=spec) if two else None
    a = o["all36"]
    rec = {"round": rnd, "name": name, "lost": a["lost"], "trades": a["trades"], "x": o["x"], "f18": o["x_first18"], "l18": o["x_last18"], "live": o["x_live"], "costs": o["x_costs"],
           "nobig": o["x_nobig"], "fall": a["deepest_fall_pct"], "big": o["big_wins"], "ref": o["extra_refused"], "days": o["days"], "passes": o["passes"], "strict": o["passes_strict"], "end_rs": a["end_rs"]}
    if t2: rec["two"] = [t2["lost"], t2["trades"], t2["end_rs"]]
    open(LOG, "a").write(json.dumps(rec) + "\n")
    if not quiet or o["passes"]: print(AK.line(name, o, t2))
    return o, by, ref
