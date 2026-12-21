"""a01 (15 Dec): filter B variations with rule G kept as it is. Read-only helpers.
A variant is {"name", "parts": [{"who", "reading", "thr", "low"}...], "mode": "or" | "and", "g": True, "cond": "four"}.
who: 'lead' (the book in the Leader's place), a book name, 'rest' (the three other books), 'all'.
Every reading is taken one second before the signal (extra.pkl from build_extra.py, else bkit.FE). A missing reading refuses nothing."""
import sys, os, json, pickle, glob
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bkit as BK, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
EX = {}
for f in sorted(glob.glob(os.path.join(HERE, "extra_*.pkl"))):
    P = pickle.load(open(f, "rb")); EX.update(P["rows"])
OPEN, CLOSE, MID = P["OPEN"], P["CLOSE"], P["MID"]
DAYS = BK.K.DAYS

def val(day, b, t, reading):
    k = (day, b, round(float(t["t_in"])))
    x = EX.get(k)
    if x is not None and reading in x:
        return x[reading]
    f = BK.FE.get(k)
    return f.get(reading, np.nan) if f else np.nan

def applies(who, b, ctx):
    return (who == "all") or (who == "lead" and b == ctx["lead"]) or (who == "rest" and b != ctx["lead"]) or (who == "family" and BK.fam(b) == "Leader") or who == b

def f_rule(parts, mode="or"):
    def rule(day, trig, m, t, closed, ctx):
        b = m["book"]; hits = []
        for p in parts:
            if not applies(p["who"], b, ctx):
                if mode == "and": return None
                continue
            v = val(day, b, t, p["reading"])
            hit = bool(v is not None and np.isfinite(v) and (v < p["thr"] if p.get("low", True) else v > p["thr"]))
            if mode == "and" and not hit: return None
            if hit: hits.append("%s %s %.3g" % (p["reading"], "under" if p.get("low", True) else "over", p["thr"]))
        return ("F: " + " & ".join(hits))[:70] if hits else None
    return rule

def build(v):
    f = f_rule(v["parts"], v.get("mode", "or")) if v.get("parts") else None
    g = BK.g_rule() if v.get("g", True) else None
    return BK.both(g, f)

_base = {}
def base(cond="four"):
    if cond not in _base: _base[cond] = BK.run(BK.CONDUCTORS[cond])[0]
    return _base[cond]

def go(v, days=None):
    by, ref = BK.run(BK.CONDUCTORS[v.get("cond", "four")], build(v))
    o, sc = BK.summary(by, ref, base(v.get("cond", "four")))
    fr = [r for r in ref if r["rule"].startswith("F:")]
    o["f_refused"] = [sum(r["ret_pct"] <= 0 for r in fr), sum(0 < r["ret_pct"] < 20 for r in fr), sum(r["ret_pct"] >= 20 for r in fr)]
    o["f_keys"] = sorted("%s %s %s %s" % (r["day"], r["time"], r["book"], r["ret_pct"]) for r in fr)
    return o, sc, by, ref

def row(v, o):
    a = o["all36"]
    return {"name": v["name"], "v": v, "lost": a["lost"], "trades": a["trades"], "end": a["end_rs"], "fall": a["deepest_fall_pct"],
            "live": o["live10"]["end_rs"], "live_lt": [o["live10"]["lost"], o["live10"]["trades"]], "first18": o["first18"]["end_rs"], "last18": o["last18"]["end_rs"],
            "nobig": o["no_big_days"]["end_rs"], "costs": o["real_costs"]["end_rs"], "days": o["days"], "refused": o["refused"], "f_refused": o["f_refused"], "f_keys": o["f_keys"]}

def sweep(variants, out):
    done = set()
    p = os.path.join(HERE, out)
    if os.path.exists(p):
        done = {json.loads(l)["name"] for l in open(p, encoding="utf-8")}
    import time; t0 = time.time(); n = 0
    with open(p, "a", encoding="utf-8") as fh:
        for v in variants:
            if v["name"] in done: continue
            if time.time() - t0 > 85: break
            o, sc, by, ref = go(v); fh.write(json.dumps(row(v, o), default=str) + "\n"); fh.flush(); n += 1
    left = sum(1 for v in variants if v["name"] not in done) - n
    print("ran", n, "left", left, "sec", round(time.time() - t0))

def fmt(r):
    return "%-46s L %3d /%3d  Rs %14s fall %6.1f | live %9s | f18 %10s l18 %11s | nobig %11s | costs %10s | days +%d -%d | ref %s f %s" % (
        r["name"][:46], r["lost"], r["trades"], format(r["end"], ","), r["fall"], format(r["live"], ","), format(r["first18"], ","), format(r["last18"], ","),
        format(r["nobig"], ","), format(r["costs"], ","), r["days"][0], r["days"][1], r["refused"], r["f_refused"])
