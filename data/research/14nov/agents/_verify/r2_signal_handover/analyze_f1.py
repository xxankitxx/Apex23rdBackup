"""analysis of verify_f1.py's store: idea vs arena.pool, delays, random null, concentration."""
import os, sys, pickle, json
OUT = r"D:\ApexOptions\data\research\14nov\agents\_verify\r2_signal_handover"
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

STORE = pickle.load(open(os.path.join(OUT, "store.pkl"), "rb"))
SEEDS = [11, 23, 37, 41, 53]


def dd_of(split, typ):
    days = arena.sessions(split)
    return [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
            and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


def frame(key, days, seed=None):
    rows = []
    for d in days:
        r = STORE.get(d)
        if not r:
            continue
        L = r[key] if seed is None else r[key].get(seed, [])
        for t in L:
            rows.append(dict(t, day=d))
    return pd.DataFrame(rows)


def st(T, days):
    s = arena.stats(T, days)
    return {k: s.get(k) for k in ("trades", "per_day", "winners", "per_trade", "day_sum", "t")}


res = {}
for sp in ("found", "judged", "window"):
    for typ in ("normal", "expiry"):
        days = dd_of(sp, typ)
        I = frame("idea", days); P = frame("pool", days)
        si, sp_ = st(I, days), st(P, days)
        r = dict(idea=si, pool=sp_, pooled_gain=round((si.get("day_sum") or 0) - (sp_.get("day_sum") or 0), 1))
        for dl in (30, 120):
            r[f"d{dl}"] = st(frame(f"d{dl}", days), days)
        nl = [st(frame("null", days, s), days) for s in SEEDS]
        r["null"] = nl
        r["null_mean"] = {k: round(float(np.mean([x.get(k) or 0 for x in nl])), 2) for k in ("trades", "per_trade", "day_sum", "winners")}
        r["null_sd"] = {k: round(float(np.std([x.get(k) or 0 for x in nl], ddof=1)), 2) for k in ("per_trade", "day_sum")}
        r["null_short"] = int(sum(STORE[d]["null_short"] for d in days if d in STORE))
        r["sig_vs_trades"] = (int(sum(STORE[d]["n_sig"] for d in days if d in STORE)), int(sum(len(STORE[d]["idea"]) for d in days if d in STORE)))
        res[(sp, typ)] = r
        print(f"\n== {sp} {typ}  ({len(days)} days)  signals/trades {r['sig_vs_trades']}  null short {r['null_short']}")
        print("  idea ", si)
        print("  pool ", sp_, " pooled_gain", r["pooled_gain"])
        print("  d30  ", r["d30"]); print("  d120 ", r["d120"])
        print("  null mean", r["null_mean"], "sd", r["null_sd"])
        for s, x in zip(SEEDS, nl):
            print("     seed", s, x)


def conc(typs):
    parts = []
    for sp in ("found", "judged"):
        for typ in typs:
            days = dd_of(sp, typ)
            parts.append((frame("idea", days), days))
    T = pd.concat([p[0] for p in parts], ignore_index=True)
    days = sum([p[1] for p in parts], [])
    tot = arena.stats(T, days)["day_sum"]
    top = T.sort_values("ret", ascending=False).head(5)
    rest = T.drop(top.index)
    wo = arena.stats(rest, days)["day_sum"]
    return dict(total=tot, without_top5=wo, share_pct=round(100 * (tot - wo) / tot, 1) if tot else None,
                top5=[(r.day, r.tag, round(r.ret, 1)) for r in top.itertuples()], simple_share=round(100 * top.ret.sum() / T.ret.sum(), 1))


print("\nconcentration normal:", conc(("normal",)))
print("concentration normal+expiry:", conc(("normal", "expiry")))
pickle.dump(res, open(os.path.join(OUT, "analysis.pkl"), "wb"))
