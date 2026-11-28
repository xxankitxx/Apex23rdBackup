"""concentration of F2: share of the idea's total day_sum (found + judged) from its 5 best trades (sum-of-returns and
removal-based), normal days (the claim) and normal + expiry; null summary vs idea (found, judged, window)."""
import os, sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s
V = r"D:\ApexOptions\data\research\14nov\agents\_verify\kalman_cp\F2"
T = pd.read_parquet(os.path.join(V, "tr_eval.parquet"))


def ddays(sp, typ):
    return [d for d in arena.sessions(sp) if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry")
            and (typ == "normal" or arena.has_wx(d)) and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


for typs in (("normal",), ("normal", "expiry")):
    days = {sp: sum((ddays(sp, t) for t in typs), []) for sp in ("found", "judged")}
    tot = 0.0; parts = []
    for sp in ("found", "judged"):
        Tt = T[(T.split == sp) & T.day.isin(days[sp])]
        tot += arena.stats(Tt, days[sp])["day_sum"]; parts.append(Tt)
    P = pd.concat(parts)
    top = P.sort_values("ret", ascending=False).head(5)
    rem = sum(arena.stats(P[(P.split == sp) & ~P.index.isin(top.index)], days[sp]).get("day_sum", 0.0) for sp in ("found", "judged"))
    print(typs, "trades", len(P), "day_sum found+judged", round(tot, 1), "top5", top.ret.round(1).tolist(), "sum", round(top.ret.sum(), 1),
          "share% sum", round(100 * top.ret.sum() / tot, 1), "| without top5", round(rem, 1), "share% removal", round(100 * (tot - rem) / tot, 1))
    print(top[["day", "split", "side", "tag", "i_in", "ret", "why", "dte"]].to_string(index=False))
    # top-10 too
    t10 = P.sort_values("ret", ascending=False).head(10)
    rem10 = sum(arena.stats(P[(P.split == sp) & ~P.index.isin(t10.index)], days[sp]).get("day_sum", 0.0) for sp in ("found", "judged"))
    print("   without top10 day_sum", round(rem10, 1))
    print("   by tag:", P.groupby(["split", "tag"]).ret.agg(["count", "mean", "sum"]).round(2).to_dict("index"))

R = pd.read_csv(os.path.join(V, "res_tests.csv"))
for typ in ("normal", "expiry", "both"):
    for sp in ("found", "judged", "window"):
        s = R[(R.split == sp) & (R.days_type == typ)].set_index("variant")
        if "idea" not in s.index:
            continue
        n = s[s.index.str.startswith("null_")]
        i = s.loc["idea"]
        line = [f"{typ:6s} {sp:6s} idea trades {i.trades:.0f} pt {i.per_trade:6.2f} ds {i.day_sum:7.1f}"]
        for c in ("per_trade", "day_sum", "pooled_gain"):
            mu, sd = n[c].mean(), n[c].std(ddof=1)
            line.append(f"{c}: null {mu:7.2f}+-{sd:6.2f} [{n[c].min():.1f},{n[c].max():.1f}] z {(i[c] - mu) / sd:5.2f}")
        print(" | ".join(line))
