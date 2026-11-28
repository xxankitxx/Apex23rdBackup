import os, sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s
OUT = os.path.dirname(os.path.abspath(__file__)); SEEDS = [11, 23, 37, 51, 73]
def daylist(sp, typ):
    return [d for d in arena.sessions(sp) if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry")
            and (typ == "normal" or arena.has_wx(d)) and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
DL = {(sp, typ): daylist(sp, typ) for sp in ("found", "judged", "window") for typ in ("normal", "expiry")}
I1 = pd.read_parquet("var_idea.parquet"); I2 = pd.read_parquet("var_idea2.parquet"); D30 = pd.read_parquet("var_d30.parquet")
R = {s: pd.read_parquet(f"var_rnd{s}.parquet") for s in SEEDS}
for (sp, typ), dd in DL.items():
    a = arena.stats(I2, dd); b = arena.stats(I1, dd)
    if not a.get("trades"): continue
    ns = [arena.stats(R[s], dd) for s in SEEDS]
    pt = [x.get("per_trade", np.nan) for x in ns]; ds = [x.get("day_sum", np.nan) for x in ns]; w = [x.get("winners", np.nan) for x in ns]
    print(f"{sp:7s} {typ:7s} idea2 n {a['trades']} pt {a['per_trade']:6.2f} ds {a['day_sum']:7.1f} w {a['winners']} t {a['t']} (phaseB pt {b['per_trade']} ds {b['day_sum']}) | "
          f"nullC pt {np.mean(pt):6.2f} sd {np.std(pt, ddof=1):5.2f} {[round(p,2) for p in pt]}  ds {np.mean(ds):7.1f} sd {np.std(ds, ddof=1):6.1f} {[round(p,1) for p in ds]} w {np.mean(w):.1f}")
    for tag in ("fa_S10", "fo_S60"):
        ai = arena.stats(I2[I2.tag == tag], dd)
        pr = [arena.stats(R[s][R[s].tag == "null_" + tag], dd).get("per_trade", np.nan) for s in SEEDS]
        if ai.get("trades"):
            print(f"      {tag} idea pt {ai['per_trade']:6.2f} (n {ai['trades']})  nullC pt mean {np.nanmean(pr):6.2f} {[round(p,2) for p in pr]}")
# delay: per-day differences on judged normal
dd = DL[("judged", "normal")]
f = lambda T: T[T.day.isin(dd)].groupby("day").ret.apply(lambda r: 100 * (np.prod(1 + r.to_numpy() / 100) - 1)).reindex(dd).fillna(0)
x = f(I1); y = f(D30); diff = (y - x).sort_values()
print("\njudged normal day_sum idea", round(x.sum(), 1), "d30", round(y.sum(), 1), "diff", round(diff.sum(), 1))
print("worst 8 day diffs", diff.head(8).round(1).to_dict()); print("best 5", diff.tail(5).round(1).to_dict())
print("diff without worst 5 days", round(diff.iloc[5:].sum(), 1), " days d30 worse:", int((diff < -1).sum()), "better:", int((diff > 1).sum()))
