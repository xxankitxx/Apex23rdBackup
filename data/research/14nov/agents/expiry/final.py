"""FINAL: the three finalists through arena.evaluate - found, judged and window, expiry days, each ONCE, after tuning
was finished on found (scans 1-7). Trades saved per finalist; per-day results and the leg breakdown printed."""
import sys, os
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena

OUT = r"D:\ApexOptions\data\research\14nov\agents\expiry"
FIN = {"F1_xmom": "gen_xmom.py", "F2_xmom_rv": "gen_xmom_rv.py", "F3_xmom_orfade": "gen_xmom_orfade.py"}
for sp in ("found", "judged", "window"):
    dd = [d for d in arena.sessions(sp) if arena.is_expiry(d) and arena.has_wx(d)]
    print(sp, "expiry days priced:", len(dd), dd, flush=True)
allR = []
for name, f in FIN.items():
    R = arena.evaluate(os.path.join(OUT, f), name=name, splits=("found", "judged", "window"), day_types=("expiry",),
                       save=os.path.join(OUT, f"final_{name}_trades.parquet"))
    arena.record("expiry", name + "@final", R, "finalist: found + judged + window, evaluated once after tuning on found")
    arena.report(R)
    allR.append(R)
    print(flush=True)
R = pd.concat(allR, ignore_index=True)
R.to_csv(os.path.join(OUT, "final.csv"), index=False)
comp = lambda r: 100 * (np.prod(1 + np.asarray(r) / 100) - 1)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
C = arena.champion_trades()
for name in FIN:
    T = pd.read_parquet(os.path.join(OUT, f"final_{name}_trades.parquet"))
    oos = T[T.split != "found"]
    print(name, "out-of-sample per day:")
    print(oos.groupby(["split", "day"]).agg(trades=("ret", "size"), day=("ret", comp), win=("ret", lambda r: (r > 0).mean())).round(1).to_string())
    print(T.groupby(["split", "tag"]).ret.agg(["count", "mean", lambda r: (r > 0).mean()]).round(2).to_string())
    print()
# the shared champion cache predates today's minute-history downloads: expiry days priced now but missing from it
# would count as champion-flat days in the pooled columns. Re-price the champion on every expiry day of each split
# IN MEMORY (gen_champion.py through arena.trades; the shared cache is not touched) and pool again.
print("champion cache covers expiry days:", sorted(C[C.day.isin([d for d in arena.sessions() if arena.is_expiry(d)])].day.unique()))
rows = []
for sp in ("found", "judged", "window"):
    dd = [d for d in arena.sessions(sp) if arena.is_expiry(d) and arena.has_wx(d) and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
    Cf = arena.trades(os.path.join(r"D:\ApexOptions\data\research\14nov\work", "gen_champion.py"), dd, day_types=("expiry",))
    for name in FIN:
        T = pd.read_parquet(os.path.join(OUT, f"final_{name}_trades.parquet"))
        T = T[T.day.isin(dd)].drop(columns=["split"])
        both = arena.pool(Cf, T) if len(T) else Cf
        sc, sb, si = arena.stats(Cf, dd), arena.stats(both, dd), arena.stats(T, dd)
        rows.append(dict(idea=name, split=sp, days=len(dd), idea_day_sum=si.get("day_sum"), idea_t=si.get("t"), champ_fresh_trades=sc.get("trades"),
                         champ_fresh_day_sum=sc.get("day_sum"), champ_fresh_per_trade=sc.get("per_trade"), pooled_fresh_day_sum=sb.get("day_sum"),
                         pooled_fresh_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1), pooled_fresh_trades=sb.get("trades"), pooled_fresh_t=sb.get("t")))
    print(sp, "champion fresh per day:", Cf.groupby("day").ret.apply(comp).round(1).to_dict() if len(Cf) else {}, flush=True)
P = pd.DataFrame(rows)
P.to_csv(os.path.join(OUT, "final_pooled_fresh.csv"), index=False)
print(P.to_string(index=False))
