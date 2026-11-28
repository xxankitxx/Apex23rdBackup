"""Leave-one-out on the pm_off schedule (found only), and per-stream clock diagnostics (alone, by clock block)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import council as C, arena
import t1_found as T1

NORM1 = T1.endat(T1.NORM0, "13:00"); EXP1 = T1.endat(T1.EXP0, "13:00")
print("pm_off normal", NORM1); print("pm_off expiry", EXP1)
B, CH, DAYS = T1.B, T1.CH, T1.DAYS

# per-stream, by clock block, ALONE (reference)
blocks = [("09:15", "09:45"), ("09:45", "11:00"), ("11:00", "12:00"), ("12:00", "13:00"), ("13:00", "14:15"), ("14:15", "15:00")]
for typ, sts in (("normal", ["orbL", "f3rt", "thr", "s10", "xf", "hmm", "s60f", "pb"]), ("expiry", ["f3rt", "s10", "hmm", "s60f"])):
    print(f"\n{typ}: alone by block  (trades, per_trade, day_sum)")
    for st in sts:
        cells = []
        for a, b in blocks:
            T = C.replay(B, [(st, a, b)], typ)
            T = T[T.day.isin(DAYS[typ])] if len(T) else T
            r = arena.stats(T, DAYS[typ])
            cells.append(f"{r.get('trades',0):4d} {r.get('per_trade',0):6.2f} {r.get('day_sum',0):7.1f}")
        print(f"  {st:5s} | " + " | ".join(cells))

# LOO
rows = []
for typ, units in (("normal", NORM1), ("expiry", EXP1)):
    full = C.replay(B, units, typ); full = full[full.day.isin(DAYS[typ])]
    rf = C.score(full, DAYS[typ], CH)
    rows.append(dict(days=typ, drop="(none)", **{k: rf.get(k) for k in ("trades", "per_day", "per_trade", "day_sum", "t", "pooled_gain", "idea_in_pool", "champ_displaced")}))
    for k in range(len(units)):
        u2 = units[:k] + units[k + 1:]
        T = C.replay(B, u2, typ); T = T[T.day.isin(DAYS[typ])] if len(T) else T
        r = C.score(T, DAYS[typ], CH)
        h1, h2 = C.halves(T, DAYS[typ], CH)
        rows.append(dict(days=typ, drop=units[k][0], h1=h1.get("day_sum", 0), h2=h2.get("day_sum", 0),
                         **{k2: r.get(k2) for k2 in ("trades", "per_day", "per_trade", "day_sum", "t", "pooled_gain", "idea_in_pool", "champ_displaced")}))
        R = pd.DataFrame([dict(idea=f"pm_off-{units[k][0]}", split="found", days=typ, **{a: b for a, b in r.items()})])
        arena.record(T1.THEME, f"loo_pm_off_minus_{units[k][0]}_{typ}", R, "bank replay found, leave-one-out")
L = pd.DataFrame(rows)
for typ in ("normal", "expiry"):
    x = L[L.days == typ].copy()
    base = x[x["drop"] == "(none)"].iloc[0]
    x["adds_alone"] = (base.day_sum - x.day_sum).round(1); x["adds_pooled"] = (base.pooled_gain - x.pooled_gain).round(1)
    x["adds_neutral"] = (base.idea_in_pool - x.idea_in_pool).round(1)
    print("\n", x.to_string(index=False))
L.to_csv(os.path.join(HERE, "t2_loo.csv"), index=False)
