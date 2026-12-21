import json, os, numpy as np, dk
from dk import AK
HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "variants.jsonl")


def al(s, t, k):
    v = s[k]; return dk.sgn(t["rr"]) * v if v == v else float("nan")


def mk(books, side, fn, tag="daykind"):
    """refuse a trade of `books` (names or families; None = any) on `side` ('CE'/'PE'/None) when fn(readings, t) is true."""
    def rule(day, trig, m, t, closed, ctx):
        b = m["book"]
        if books and b not in books and AK.fam(b) not in books: return None
        if side and t["rr"] != side: return None
        s = dk.at(day, trig)
        return tag if fn(s, t) else None
    return rule


def ev(name, rule, rnd, quiet=False, two=False, **kw):
    by, ref = AK.run(extra=rule, **kw); o = AK.score(by, ref); t2 = AK.two(extra=rule, **kw) if two else None
    a = o["all36"]
    rec = {"round": rnd, "name": name, "lost": a["lost"], "trades": a["trades"], "x": o["x"], "f18": o["x_first18"], "l18": o["x_last18"], "live": o["x_live"], "costs": o["x_costs"], "nobig": o["x_nobig"],
           "ref": o["extra_refused"], "days": o["days"], "big": o["big_wins"], "passes": o["passes"], "strict": o["passes_strict"], "fall": a["deepest_fall_pct"]}
    if t2: rec["two"] = [t2["lost"], t2["trades"], t2["end_rs"]]
    open(LOG, "a").write(json.dumps(rec) + "\n")
    if not quiet or o["passes"]: print(AK.line(name, o, t2))
    return o, by, ref
