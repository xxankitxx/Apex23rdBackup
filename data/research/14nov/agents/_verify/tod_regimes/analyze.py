"""Scores the variants written by verify.py with arena.stats on exactly the day lists arena.evaluate uses."""
import os, sys, json
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

OUT = os.path.dirname(os.path.abspath(__file__))
SEEDS = [11, 23, 37, 51, 73]


def daylist(sp, typ):
    return [d for d in arena.sessions(sp) if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry")
            and (typ == "normal" or arena.has_wx(d)) and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


DL = {(sp, typ): daylist(sp, typ) for sp in ("found", "judged", "window") for typ in ("normal", "expiry")}
V = {}
for k in ["idea", "d30", "d120"] + [f"ind{s}" for s in SEEDS] + [f"seq{s}" for s in SEEDS]:
    V[k] = pd.read_parquet(os.path.join(OUT, f"var_{k}.parquet"))

rows = []
for k, T in V.items():
    for (sp, typ), dd in DL.items():
        st = arena.stats(T, dd)
        rows.append(dict(var=k, split=sp, days=typ, **st))
S = pd.DataFrame(rows)
S.to_csv(os.path.join(OUT, "variants.csv"), index=False)
cols = ["var", "split", "days", "sessions", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "days_up", "days_down"]
with pd.option_context("display.width", 220, "display.max_rows", 200):
    print(S[[c for c in cols if c in S]].to_string(index=False))

# null summary
print("\nNULL SUMMARY (mean / sd over 5 seeds) vs idea")
for fam in ("ind", "seq"):
    for (sp, typ) in DL:
        x = S[(S["var"].str.startswith(fam)) & (S.split == sp) & (S.days == typ)]
        idea = S[(S["var"] == "idea") & (S.split == sp) & (S.days == typ)].iloc[0]
        if not len(x) or not idea.get("trades"):
            continue
        print(f"{fam:4s} {sp:7s} {typ:7s} null trades {x.trades.mean():6.1f}  per_trade {x.per_trade.mean():6.2f} (sd {x.per_trade.std():5.2f})  "
              f"day_sum {x.day_sum.mean():7.1f} (sd {x.day_sum.std():6.1f})  winners {x.winners.mean():5.1f}  | idea per_trade {idea.per_trade:6.2f} day_sum {idea.day_sum:7.1f}")

# per regime of the idea
T = V["idea"]
print("\nIDEA by regime tag")
for (sp, typ), dd in DL.items():
    for tag in ("fa_S10", "fo_S60"):
        st = arena.stats(T[T.tag == tag], dd)
        if st.get("trades"):
            print(sp, typ, tag, {k: st[k] for k in ("trades", "winners", "per_trade", "day_sum", "t")})
for fam in ("ind", "seq"):
    for (sp, typ), dd in DL.items():
        if typ != "normal" or sp == "window":
            continue
        for tag in ("fa_S10", "fo_S60"):
            pt = [arena.stats(V[f"{fam}{s}"][V[f"{fam}{s}"].tag == "null_" + tag], dd).get("per_trade", np.nan) for s in SEEDS]
            print(fam, sp, typ, tag, "null per_trade mean", round(np.nanmean(pt), 2), [round(p, 2) for p in pt])


# concentration on the idea (normal days found + judged; also with found expiry)
def day_sum(T, dd):
    return arena.stats(T, dd).get("day_sum", 0.0)


for label, keys in (("normal found+judged", [("found", "normal"), ("judged", "normal")]),
                    ("all found+judged", [("found", "normal"), ("judged", "normal"), ("found", "expiry")])):
    dd = sum((DL[k] for k in keys), [])
    Ti = T[T.day.isin(dd)].reset_index(drop=True)
    tot = sum(day_sum(Ti, DL[k]) for k in keys)
    top = Ti.ret.nlargest(5)
    Tz = Ti.copy(); Tz.loc[top.index, "ret"] = 0.0
    wo = sum(day_sum(Tz, DL[k]) for k in keys)
    print(f"\nCONCENTRATION {label}: total day_sum {tot:.1f}; without the 5 best trades {wo:.1f}; share {100 * (tot - wo) / tot:.1f} %;"
          f" sum of 5 best rets {top.sum():.1f} ({100 * top.sum() / tot:.1f} % of total); top5 = {[round(v, 1) for v in top]}")
    print(Ti.loc[top.index, ["day", "tag", "side", "i_in", "ret", "why", "price"]].to_string())

# idea phase A vs phase B consistency
A = pd.read_parquet(os.path.join(OUT, "rerun_trades.parquet"))
print("\nphase A trades", len(A), "phase B idea trades", len(T), "ret sum A", round(A.ret.sum(), 2), "B", round(T.ret.sum(), 2))
