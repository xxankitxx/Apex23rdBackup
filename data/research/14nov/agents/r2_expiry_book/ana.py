"""score every lab variant on the FOUND expiry days with arena.stats / arena.pool and log each with arena.record.
For each variant: alone; pooled with the cached champion (champion first on a tie); pooled with the champion's
expiry entries on hold 2700 (from the lab); the zero-return null of the same trades pooled with the champion
(how much of the pooled gain is only crowding out the champion); found halves (May-Jul / Aug-Oct)."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

REC_ON = "--record" in sys.argv
T = pd.read_parquet(os.path.join(HERE, "lab_found_trades.parquet"))
C = arena.champion_trades()
days = [d for d in arena.sessions("found") if d in lab1s.meta() and arena.is_expiry(d) and arena.has_wx(d)
        and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
H1 = [d for d in days if d <= "2026-07-31"]; H2 = [d for d in days if d > "2026-07-31"]
Ce = C[C.day.isin(days)]
CH = T[T["var"] == "champ|h2700|q0|all"].drop(columns="var")
sc = arena.stats(Ce, days)
print("champion cache, found expiry:", sc)
print("champion lab h900:", arena.stats(T[T["var"] == "champ|hdef|q0|all"], days))
rows = []
for v, g in T.groupby("var"):
    g = g.drop(columns="var")
    s = arena.stats(g, days)
    b = arena.stats(arena.pool(Ce, g), days)
    b27 = arena.stats(arena.pool(CH, g), days)
    bn = arena.stats(arena.pool(Ce, g.assign(ret=0.0)), days)
    r = dict(idea=v, split="found", days="expiry", **s, champ_trades=sc["trades"], champ_day_sum=sc["day_sum"], champ_winners=sc["winners"],
             pooled_trades=b.get("trades", 0), pooled_day_sum=b.get("day_sum", 0), pooled_winners=b.get("winners"),
             pooled_gain=round(b.get("day_sum", 0) - sc["day_sum"], 1), null_gain=round(bn.get("day_sum", 0) - sc["day_sum"], 1),
             pooled27_day_sum=b27.get("day_sum", 0), h1=arena.stats(g, H1).get("day_sum", 0), h2=arena.stats(g, H2).get("day_sum", 0),
             med=round(g.ret.median(), 2) if len(g) else np.nan)
    rows.append(r)
    if REC_ON:
        arena.record("r2_expiry_book", "lab:" + v, pd.DataFrame([r]), note="lab.py one-pass found expiry scan (run_day, memoised pricing)")
R = pd.DataFrame(rows)
R.to_csv(os.path.join(HERE, "ana_found.csv"), index=False)
cols = ["idea", "trades", "per_day", "winners", "per_trade", "med", "day_sum", "t", "days_up", "h1", "h2", "pooled_day_sum", "pooled_gain", "null_gain", "pooled27_day_sum"]
with pd.option_context("display.width", 250, "display.max_rows", 400):
    print(R[cols].sort_values("idea").to_string(index=False))
