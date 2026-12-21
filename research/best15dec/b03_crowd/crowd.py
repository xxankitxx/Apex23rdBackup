"""b03_crowd: what the other books are doing at the signal second. Only facts known at `trig`:
a book is 'in a trade now' when t_in <= trig < t_out (its exit/result NOT read); a result is read only when t_out <= trig."""
import os, sys
sys.path.insert(0, r"D:\ApexOptions\research\best15dec")
import numpy as np
import akit as AK
OWN = {"ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk", "spot_pb45"}
GROUPS = {
    "all": lambda b: True,
    "sis": lambda b: "c20_9" in b,
    "fade": lambda b: "fade" in b,
    "fc": lambda b: b.startswith("p02_") or b.startswith("p05_"),
    "t28": lambda b: b.startswith("t28_"),
    "spot": lambda b: b.startswith("spot_"),
    "m": lambda b: b[:2] in ("m1", "m2", "ga"),
    "lvl": lambda b: b.startswith("lvl_"),
    "ctl": lambda b: b[:3] in ("n01", "n02", "n06", "s01", "s03"),
    "edge": lambda b: b.startswith("edge_"),
}
_C = {}


def flat(day, D):
    """every other book's trades of the day as arrays (cached)."""
    if day in _C: return _C[day]
    rows = []
    for b, tr in D.items():
        if b in OWN: continue
        for x in tr:
            try: rows.append((b, x["rr"], float(x["t_in"]), float(x["t_out"]), float(x["ret_pct"])))
            except Exception: pass
    o = {"b": np.array([r[0] for r in rows]), "ce": np.array([r[1] == "CE" for r in rows]), "ti": np.array([r[2] for r in rows]),
         "to": np.array([r[3] for r in rows]), "ret": np.array([r[4] for r in rows])}
    o["g"] = {g: np.array([f(r[0]) for r in rows], bool) for g, f in GROUPS.items()}
    _C[day] = o; return o


def feats(day, trig, side, D):
    F = flat(day, D); f = {}
    if len(F["ti"]) == 0: return f
    same = F["ce"] == (side == "CE"); trig = float(trig)
    opened = F["ti"] <= trig; live = opened & (F["to"] > trig); done = F["to"] <= trig
    for g, gm in F["g"].items():
        for sn, sm in (("s", same), ("o", ~same)):
            f[f"in_{g}_{sn}"] = int(len(set(F["b"][live & gm & sm])))                    # books in a paper trade now
            if g in ("all", "sis", "t28", "spot", "fade", "fc"):
                for w in (1, 5, 15):
                    f[f"op{w}_{g}_{sn}"] = int((opened & gm & sm & (F["ti"] > trig - 60 * w)).sum())      # opened in the last w min
                for w in (15, 30, 60, 999):
                    k = done & gm & sm & (F["to"] > trig - 60 * w); n = int(k.sum())
                    f[f"n{w}_{g}_{sn}"] = n
                    f[f"w{w}_{g}_{sn}"] = int((F["ret"][k] > 0).sum())
                    f[f"l{w}_{g}_{sn}"] = n - f[f"w{w}_{g}_{sn}"]
                    f[f"avg{w}_{g}_{sn}"] = float(F["ret"][k].mean()) if n else float("nan")
                    f[f"wr{w}_{g}_{sn}"] = f[f"w{w}_{g}_{sn}"] / n if n else float("nan")
        f[f"net_{g}"] = f[f"in_{g}_s"] - f[f"in_{g}_o"]
    for w in (40, 45, 50, 55, 65, 70, 75, 90, 120):                    # neighbouring look-back windows, every other book
        for sn, sm in (("s", same), ("o", ~same)):
            k = done & sm & (F["to"] > trig - 60 * w); n = int(k.sum())
            f[f"n{w}_all_{sn}"] = n; f[f"wr{w}_all_{sn}"] = float((F["ret"][k] > 0).mean()) if n else float("nan")
            f[f"avg{w}_all_{sn}"] = float(F["ret"][k].mean()) if n else float("nan")
    # age of the crowd: seconds the oldest / newest same-side open trade has been running
    k = live & same & F["g"]["all"]
    f["age_old_s"] = float(trig - F["ti"][k].min()) if k.any() else float("nan")
    f["age_new_s"] = float(trig - F["ti"][k].max()) if k.any() else float("nan")
    k = done & same
    f["since_done_s"] = float(trig - F["to"][k].max()) if k.any() else float("nan")
    f["last_done_ret_s"] = float(F["ret"][k][np.argmax(F["to"][k])]) if k.any() else float("nan")
    k = done & ~same
    f["last_done_ret_o"] = float(F["ret"][k][np.argmax(F["to"][k])]) if k.any() else float("nan")
    return f


def collect(two=False):
    """features of every trade alpha takes (rule is called only after alpha's own rules said yes)."""
    rec = {}
    def r(day, trig, m, t, closed, ctx):
        rec[(day, m["book"], round(float(t["t_in"])))] = dict(feats(day, trig, t["rr"], ctx["all"]), trig=float(trig))
        return None
    if two: led = AK.two(extra=r)["ledger"]
    else:
        by, ref = AK.run(extra=r); led = AK.K.evaluate(by)["ledger"]
    out = []
    for x in led:
        f = rec.get((x["day"], x["book"], round(float(x["t_in"]))))
        if f is None: continue
        out.append(dict(f, day=x["day"], book=x["book"], side=x["side"], ret=x["ret_pct"], t_in=x["t_in"], fam=AK.fam(x["book"])))
    return out
