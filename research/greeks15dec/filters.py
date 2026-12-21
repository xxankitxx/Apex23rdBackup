"""15 Dec: every one-reading Greek filter, applied inside the account (a refused trade frees the account for the next signal).
Writes filters.json.   py -3.13 filters.py"""
import json, os, pickle, sys, time
import numpy as np
os.environ.setdefault("APEX_PORT", "8991")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "rule3_15dec"))
import r3kit as R
K = R.K; FE = pickle.load(open(os.path.join(HERE, "feat.pkl"), "rb"))
SKIP = ("ret", "book", "day", "side", "t_in", "tod", "hold_min"); NAMES = [k for k in next(iter(FE.values())) if k not in SKIP]
H1 = set(K.DAYS[:18]); LIVE = set(K.LIVE)
base_by, _ = R.run(None)
ACC = [FE[(d, x["src"], round(float(x["t_in"])))] for d in K.DAYS for x in base_by[d]]


def make(name, thr, low, books=None):
    def rule(day, trig, m, t, closed, ctx):
        if books and m["book"] not in books:
            return None
        f = FE.get((day, m["book"], round(float(t["t_in"]))))
        if not f or not np.isfinite(f[name]):
            return None
        return "greek" if (f[name] < thr if low else f[name] > thr) else None
    return rule


def score(rule):
    by, ref = R.run(rule); sc = K.evaluate(by)
    o = {k: {"end_rs": sc[k]["end_rs"], "trades": sc[k]["trades"], "lost": sc[k]["lost"], "fall": sc[k]["deepest_fall_pct"]} for k in ("all36", "live10", "first18", "last18", "no_big_days", "real_costs")}
    for nm, mk in (("all", lambda d: True), ("h1", lambda d: d in H1), ("h2", lambda d: d not in H1), ("live", lambda d: d in LIVE)):
        rr = [r for r in ref if mk(r["day"])]
        o["ref_" + nm] = [sum(r["ret_pct"] <= 0 for r in rr), sum(0 < r["ret_pct"] < 20 for r in rr), sum(r["ret_pct"] >= 20 for r in rr)]
    return o, by, ref


if __name__ == "__main__":
    t0 = time.time(); out = []
    for scope, books in (("all four", None), ("Leader only", ("ts_c20_9y",))):
        for n in NAMES:
            v = np.array([f[n] for f in ACC if (not books or f["book"] in books)], float); v = v[np.isfinite(v)]
            for pc, low in ((15, True), (25, True), (35, True), (65, False), (75, False), (85, False)):
                thr = float(np.percentile(v, pc)); o, _, _ = score(make(n, thr, low, books))
                o.update(reading=n, pct=pc, low=low, thr=thr, scope=scope); out.append(o)
        json.dump(out, open(os.path.join(HERE, "filters.json"), "w"))
        print(scope, len(out), round(time.time() - t0), "s", flush=True)
